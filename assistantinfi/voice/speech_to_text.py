"""
Infinity AI — Speech to Text
Converts speech to text using Google Speech Recognition or Whisper.
"""

import os


class SpeechToText:
    """Speech-to-text engine with fallback support."""

    def __init__(self, lang: str = "bn"):
        self.lang = lang
        self.recognizer = None
        self._init_recognizer()

    def _init_recognizer(self):
        """Initialize the speech recognizer."""
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.sr = sr
            self.available = True
        except ImportError:
            self.available = False
            print("[WARN] speech_recognition not installed. Text input only.")

    def listen(self, timeout: int = 5, phrase_limit: int = 15) -> str | None:
        """Listen from microphone and return recognized text."""
        if not self.available or not self.recognizer:
            return None

        try:
            with self.sr.Microphone() as source:
                print("🎤 Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(
                    source, timeout=timeout, phrase_time_limit=phrase_limit
                )
                text = self.recognizer.recognize_google(audio, language=self.lang)
                print(f"   You said: {text}")
                return text

        except self.sr.WaitTimeoutError:
            return None
        except self.sr.UnknownValueError:
            print("[Voice] Could not understand audio.")
            return None
        except self.sr.RequestError as e:
            print(f"[Voice] Recognition error: {e}")
            return None
        except Exception as e:
            print(f"[Voice] Unexpected error: {e}")
            return None

    def listen_whisper(self, audio_path: str) -> str | None:
        """Transcribe audio file using faster-whisper (if available)."""
        try:
            from faster_whisper import WhisperModel
            model = WhisperModel("base", compute_type="int8")
            segments, info = model.transcribe(audio_path, language=self.lang[:2])
            text = " ".join(seg.text for seg in segments)
            return text.strip() if text.strip() else None
        except ImportError:
            print("[WARN] faster-whisper not installed.")
            return None
        except Exception as e:
            print(f"[Whisper] Error: {e}")
            return None

    def set_language(self, lang: str):
        """Change recognition language."""
        self.lang = lang
