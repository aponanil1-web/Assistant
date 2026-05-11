"""
Infinity AI — Audio Manager
Manages audio input/output devices, recording, and playback.
"""

import os
import wave
import time
import threading
from config.settings import TEMP_DIR


class AudioManager:
    """Manages audio recording, playback, and device selection."""

    def __init__(self):
        self._is_recording = False
        self._frames = []
        self._pyaudio = None
        self._init_pyaudio()

    def _init_pyaudio(self):
        """Initialize PyAudio."""
        try:
            import pyaudio
            self._pyaudio = pyaudio.PyAudio()
            self.pyaudio_module = pyaudio
            self.available = True
        except ImportError:
            self.available = False
        except Exception:
            self.available = False

    def list_devices(self) -> list[dict]:
        """List available audio devices."""
        if not self.available:
            return []

        devices = []
        for i in range(self._pyaudio.get_device_count()):
            info = self._pyaudio.get_device_info_by_index(i)
            devices.append({
                "index": i,
                "name": info["name"],
                "input_channels": info["maxInputChannels"],
                "output_channels": info["maxOutputChannels"],
            })
        return devices

    def record(self, duration: int = 5, filename: str = "recording.wav") -> str | None:
        """Record audio for specified duration."""
        if not self.available:
            return None

        filepath = str(TEMP_DIR / filename)

        try:
            stream = self._pyaudio.open(
                format=self.pyaudio_module.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024,
            )

            frames = []
            for _ in range(0, int(16000 / 1024 * duration)):
                data = stream.read(1024, exception_on_overflow=False)
                frames.append(data)

            stream.stop_stream()
            stream.close()

            with wave.open(filepath, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(self._pyaudio.get_sample_size(self.pyaudio_module.paInt16))
                wf.setframerate(16000)
                wf.writeframes(b"".join(frames))

            return filepath

        except Exception as e:
            print(f"[Audio] Recording error: {e}")
            return None

    def cleanup(self):
        """Clean up audio resources."""
        if self._pyaudio:
            try:
                self._pyaudio.terminate()
            except Exception:
                pass
