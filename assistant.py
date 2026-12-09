"""
Personal Voice AI Assistant
Local speech-to-text (faster-whisper) + local Ollama chat + Piper/system speech.

Requirements:
- Python 3.10+
- Ollama running locally with: ollama pull llama3.2
- A working microphone and speakers
- Optional Piper voice files in ./voices/
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
import requests
import sounddevice as sd
from faster_whisper import WhisperModel

BASE_DIR = Path(__file__).resolve().parent
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3.2"
WHISPER_MODEL = "base.en"
RECORD_SECONDS = 6
SAMPLE_RATE = 16_000
PIPER_MODEL = BASE_DIR / "voices" / "en_US-lessac-medium.onnx"
SYSTEM_PROMPT = (
    "You are Rose, a helpful, friendly personal voice assistant. "
    "Keep spoken answers clear and reasonably concise. "
    "If you are unsure, say so rather than inventing facts."
)

print("Loading speech recognition model...")
whisper = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
history: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]


def record_audio() -> np.ndarray:
    print(f"\nListening for {RECORD_SECONDS} seconds...")
    audio = sd.rec(
        int(RECORD_SECONDS * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
    )
    sd.wait()
    return np.squeeze(audio)


def transcribe(audio: np.ndarray) -> str:
    segments, _ = whisper.transcribe(audio, language="en", vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments).strip()


def ask_ollama(prompt: str) -> str:
    history.append({"role": "user", "content": prompt})
    # Keep the system message and the most recent conversation turns.
    messages = [history[0], *history[1:][-12:]]
    response = requests.post(
        OLLAMA_URL,
        json={"model": OLLAMA_MODEL, "messages": messages, "stream": False},
        timeout=120,
    )
    response.raise_for_status()
    answer = response.json()["message"]["content"].strip()
    history.append({"role": "assistant", "content": answer})
    return answer


def speak_with_piper(text: str) -> bool:
    if not PIPER_MODEL.is_file():
        return False
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp:
            output_path = Path(temp.name)
        subprocess.run(
            ["piper", "--model", str(PIPER_MODEL), "--output_file", str(output_path)],
            input=text,
            text=True,
            check=True,
            capture_output=True,
        )
        with wave.open(str(output_path), "rb") as wav_file:
            frames = wav_file.readframes(wav_file.getnframes())
            audio = np.frombuffer(frames, dtype=np.int16)
            channels = wav_file.getnchannels()
            rate = wav_file.getframerate()
            if channels > 1:
                audio = audio.reshape(-1, channels)
            sd.play(audio, rate)
            sd.wait()
        output_path.unlink(missing_ok=True)
        return True
    except (OSError, subprocess.SubprocessError, wave.Error) as exc:
        print(f"Piper unavailable: {exc}")
        try:
            output_path.unlink(missing_ok=True)
        except UnboundLocalError:
            pass
        return False


def speak(text: str) -> None:
    if speak_with_piper(text):
        return
    try:
        import pyttsx3

        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except Exception as exc:
        print(f"System speech unavailable: {exc}")


def main() -> None:
    print("\nRose is ready. Press Ctrl+C to stop.")
    speak("Hello! I'm Rose. How can I help?")
    while True:
        try:
            audio = record_audio()
            user_text = transcribe(audio)
            if not user_text:
                print("I didn't catch that. Please try again.")
                continue

            print(f"You: {user_text}")
            if user_text.lower().strip() in {"quit", "exit", "stop assistant"}:
                speak("Goodbye!")
                break

            try:
                answer = ask_ollama(user_text)
            except requests.RequestException as exc:
                answer = (
                    "I couldn't reach Ollama. Make sure Ollama is running "
                    f"and the {OLLAMA_MODEL} model is installed. Details: {exc}"
                )
            except (KeyError, ValueError, json.JSONDecodeError) as exc:
                answer = f"I couldn't understand Ollama's response: {exc}"

            print(f"Rose: {answer}")
            speak(answer)
        except KeyboardInterrupt:
            print("\nStopping Rose. Goodbye!")
            break
        except Exception as exc:
            print(f"Something went wrong: {exc}")


if __name__ == "__main__":
    main()
