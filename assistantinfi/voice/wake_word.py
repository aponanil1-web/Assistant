"""
Infinity AI — Wake Word Detection
Listens for "Hey Infinity" wake word using Porcupine or simple keyword matching.
"""

import threading
import time


class WakeWordDetector:
    """Wake word detection engine."""

    def __init__(self, wake_word: str = "hey infinity", callback=None):
        self.wake_word = wake_word.lower()
        self.callback = callback
        self._running = False
        self._thread = None
        self._porcupine_available = False

    def start(self):
        """Start listening for wake word in background thread."""
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        print(f"[WakeWord] Listening for '{self.wake_word}'...")

    def stop(self):
        """Stop wake word detection."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _listen_loop(self):
        """Main listening loop using speech recognition for wake word."""
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()

            while self._running:
                try:
                    with sr.Microphone() as source:
                        recognizer.adjust_for_ambient_noise(source, duration=0.3)
                        audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)

                        try:
                            text = recognizer.recognize_google(audio, language="en").lower()
                            if self.wake_word in text or "infinity" in text:
                                print(f"[WakeWord] Detected: '{text}'")
                                if self.callback:
                                    self.callback()
                        except sr.UnknownValueError:
                            pass
                        except sr.RequestError:
                            time.sleep(1)

                except sr.WaitTimeoutError:
                    continue
                except Exception:
                    time.sleep(0.5)

        except ImportError:
            print("[WakeWord] speech_recognition not available.")
            self._running = False

    @property
    def is_running(self) -> bool:
        return self._running
