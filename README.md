# My-own-ai — Personal Voice AI Assistant

A local-first voice assistant named **Rose**. It uses:

- **faster-whisper** for speech-to-text
- **Ollama** with `llama3.2` for local chat responses
- **Piper** for local text-to-speech when a voice model is installed
- **pyttsx3** as a system text-to-speech fallback

## Requirements

This project is designed for a desktop or laptop running Windows, macOS, or Linux. It needs Python 3.10+, a microphone, speakers, and enough memory to run the local AI models. It does not run directly as a native iPhone app.

## Setup

1. Install Python 3.10 or newer.
2. Install [Ollama](https://ollama.com).
3. Open a terminal and download the chat model:

   ```bash
   ollama pull llama3.2
   ```

4. Clone this repository, open its folder in a terminal, and install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Start Ollama, then run:

   ```bash
   python assistant.py
   ```

The first launch downloads the faster-whisper `base.en` speech model automatically.

## Optional Piper voice

For Piper speech, place the Piper voice model and its matching JSON config in the `voices/` folder. The default model path is:

```
voices/en_US-lessac-medium.onnx
voices/en_US-lessac-medium.onnx.json
```

If the Piper model or command is unavailable, Rose attempts to use your operating system's speech engine through `pyttsx3`.

## Controls

- Speak after the “Listening” prompt.
- Say **quit**, **exit**, or **stop assistant** to close Rose.
- Press **Ctrl+C** to stop at any time.

## Privacy

Audio transcription and chat inference are configured to use local models. Installing packages and downloading model files requires internet access. Audio is not intentionally sent to a hosted transcription or chat API by this program.
