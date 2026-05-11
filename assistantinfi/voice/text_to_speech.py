"""
Infinity AI — Text to Speech
Converts text to speech using gTTS or ElevenLabs.
"""

import os
import time
import threading
from config.settings import TEMP_DIR, ELEVENLABS_API_KEY


class TextToSpeech:
    """Text-to-speech engine with multiple backends."""

    def __init__(self, lang: str = "bn"):
        self.lang = lang
        self._pygame_ready = False
        self._init_pygame()

    def _init_pygame(self):
        """Initialize pygame mixer for audio playback."""
        try:
            import pygame
            pygame.mixer.init()
            self._pygame_ready = True
            self.pygame = pygame
        except Exception:
            self._pygame_ready = False
            print("[WARN] pygame not available for audio playback.")

    def speak(self, text: str, emotion: str = "calm"):
        """Speak text using the best available TTS engine."""
        if not text:
            return

        # Try ElevenLabs first (higher quality)
        if ELEVENLABS_API_KEY:
            if self._speak_elevenlabs(text, emotion):
                return

        # Fall back to gTTS
        self._speak_gtts(text)

    def _speak_elevenlabs(self, text: str, emotion: str = "calm") -> bool:
        """Speak using ElevenLabs API."""
        try:
            from elevenlabs import generate, set_api_key, Voice, VoiceSettings
            set_api_key(ELEVENLABS_API_KEY)

            audio = generate(
                text=text,
                voice="Rachel",
                model="eleven_multilingual_v2",
            )

            audio_path = str(TEMP_DIR / "elevenlabs_response.mp3")
            with open(audio_path, "wb") as f:
                f.write(audio)

            self._play_audio(audio_path)
            return True

        except ImportError:
            return False
        except Exception as e:
            print(f"[ElevenLabs] Error: {e}")
            return False

    def _speak_gtts(self, text: str) -> bool:
        """Speak using Google TTS (free, works offline-ish)."""
        try:
            from gtts import gTTS

            audio_path = str(TEMP_DIR / "gtts_response.mp3")
            tts = gTTS(text=text, lang=self.lang, slow=False)
            tts.save(audio_path)
            self._play_audio(audio_path)
            return True

        except ImportError:
            print("[WARN] gTTS not installed.")
            return False
        except Exception as e:
            print(f"[gTTS] Error: {e}")
            return False

    def _play_audio(self, audio_path: str):
        """Play an audio file using pygame."""
        if not self._pygame_ready:
            return

        try:
            self.pygame.mixer.music.load(audio_path)
            self.pygame.mixer.music.play()

            while self.pygame.mixer.music.get_busy():
                self.pygame.time.Clock().tick(10)

            self.pygame.mixer.music.unload()
        except Exception as e:
            print(f"[Audio] Playback error: {e}")
        finally:
            try:
                if os.path.exists(audio_path):
                    time.sleep(0.1)
                    os.remove(audio_path)
            except Exception:
                pass

    def stop(self):
        """Stop current playback."""
        if self._pygame_ready:
            try:
                self.pygame.mixer.music.stop()
            except Exception:
                pass

    def set_language(self, lang: str):
        """Change TTS language."""
        self.lang = lang
