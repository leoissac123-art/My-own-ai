// Cloudflare Worker: secure chat proxy for the Jarvis web app.
// Configure OPENAI_API_KEY as a Worker secret. Never place it in index.html.
export default {
  async fetch(request, env) {
    const cors = {
      "Access-Control-Allow-Origin": env.ALLOWED_ORIGIN || "*",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
      "Content-Type": "application/json"
    };
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    if (request.method !== "POST") return new Response(JSON.stringify({ error: "Use POST." }), { status: 405, headers: cors });
    if (!env.OPENAI_API_KEY) return new Response(JSON.stringify({ error: "Server is missing its AI API secret." }), { status: 503, headers: cors });
    try {
      const body = await request.json();
      if (!Array.isArray(body.messages) || body.messages.length === 0) return new Response(JSON.stringify({ error: "Send a chat message." }), { status: 400, headers: cors });
      const messages = body.messages.slice(-16).filter(m => ["user", "assistant"].includes(m.role) && typeof m.content === "string").map(m => ({ role: m.role, content: m.content.slice(0, 6000) }));
      const upstream = await fetch("https://api.openai.com/v1/chat/completions", {
        method: "POST",
        headers: { "Authorization": "Bearer " + env.OPENAI_API_KEY, "Content-Type": "application/json" },
        body: JSON.stringify({ model: env.MODEL || "gpt-4o-mini", messages: [{ role: "system", content: "You are Jarvis, a helpful, calm, respectful personal AI assistant. Speak naturally and concisely." }, ...messages], temperature: 0.7 })
      });
      const result = await upstream.json();
      if (!upstream.ok) return new Response(JSON.stringify({ error: result.error?.message || "AI provider request failed." }), { status: 502, headers: cors });
      return new Response(JSON.stringify({ reply: result.choices?.[0]?.message?.content || "I couldn't form a reply." }), { headers: cors });
    } catch {
      return new Response(JSON.stringify({ error: "Invalid request or server error." }), { status: 400, headers: cors });
    }
  }
};