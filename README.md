# Jarvis AI — Personal Voice Assistant

This repository now contains two ways to run Jarvis:

- **Cross-device web app (recommended):** a responsive installable web app for iPhone, Android, Windows, Mac, and modern browsers.
- **Python desktop assistant:** the original local-first Python version in `assistant.py`, using faster-whisper, Ollama, and optional Piper/system TTS.

## Web app: publish the website

1. Open this repository's **Settings → Pages** on GitHub.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select branch **main** and folder **/(root)**, then save.
4. Wait for GitHub Pages to publish. The site address will appear in that Pages screen.

Open the published address on any device. On iPhone/iPad, use Safari's **Share → Add to Home Screen**. On Android, use the browser menu's **Install app** or **Add to Home screen**. On desktop, use the browser's install option when available.

The app supports typed chat everywhere modern browsers are available. Microphone transcription depends on browser support (it is not available in every browser). Replies use the device's built-in speech synthesis. Jarvis selects a voice that appears masculine when the device provides one, but voice names and sound vary by device and operating system.

## Enable Jarvis AI replies

The website is static, so it needs a secure backend for AI replies. This repository includes a Cloudflare Worker in `worker/`.

1. Create a Cloudflare account and install Wrangler on a computer with Node.js.
2. From the `worker` directory, deploy the Worker with Wrangler.
3. Add your AI provider key as a server-side secret:
   ```bash
   npx wrangler secret put OPENAI_API_KEY
   npx wrangler deploy
   ```
4. Set the Worker variable `ALLOWED_ORIGIN` to your exact published GitHub Pages origin (for example, `https://OWNER.github.io`). Configure it in the Cloudflare Worker dashboard under Settings → Variables.
5. Open Jarvis, go to **Settings**, paste the deployed Worker URL, and save.

Never put an AI API key in the website, GitHub repository, or browser settings. The Worker keeps it on the server. AI provider usage may incur charges; check the provider's pricing and usage limits before enabling it. You can change the model using the Worker `MODEL` variable.

## Run the Python desktop version

Requirements: Python 3.10+, Windows/macOS/Linux, microphone, speakers, and enough memory for local models. This Python version does not run directly as a native iPhone app.

1. Install [Ollama](https://ollama.com).
2. Download the model:
   ```bash
   ollama pull llama3.2
   ```
3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Start Ollama, then run:
   ```bash
   python assistant.py
   ```

The first launch downloads the faster-whisper `base.en` speech model automatically.

### Optional Piper voice

Place a Piper voice model and matching JSON config in the `voices/` folder. The default model path is:

```
voices/en_US-lessac-medium.onnx
voices/en_US-lessac-medium.onnx.json
```

If Piper is unavailable, the Python assistant attempts to use the operating system's speech engine through `pyttsx3`.

## Privacy notes

- The Python assistant is configured for local transcription and local Ollama inference.
- The web app sends chat messages to the Worker URL you configure; the Worker forwards them to the AI provider. Do not send sensitive information.
- Microphone access is controlled by the browser and requires permission. Browser speech recognition availability and audio processing behavior vary by platform.
