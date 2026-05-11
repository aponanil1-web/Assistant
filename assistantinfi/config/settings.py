"""
Infinity AI Assistant — Configuration & Settings
Manages all environment variables, config files, and default settings.
"""

import os
import sys
import json
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "config.json"
ASSETS_DIR = BASE_DIR / "ui" / "assets"
TEMP_DIR = BASE_DIR / "temp"
TEMP_DIR.mkdir(exist_ok=True)

# ── Default Configuration ─────────────────────────────────────────────────────
DEFAULT_CONFIG = {
    "assistant_name": "Infinity",
    "language": "bn",                  # 'bn' = Bangla, 'en' = English
    "voice_speed": 1.0,
    "emotion_enabled": True,
    "auto_upgrade": False,
    "whatsapp_wait_time": 15,
    "wake_word": "hey infinity",
    "whisper_model": "base",
    "elevenlabs_voice_id": "21m00Tcm4TlvDq8ikWAM",   # Rachel voice
    "search_max_results": 5,
    "max_memory_messages": 30,
    "ui_theme": "hologram",
    "ui_opacity": 0.95,
}

# ── Environment Variables ─────────────────────────────────────────────────────
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")
SEARCH_API_KEY = os.environ.get("SEARCH_API_KEY", "")
PORCUPINE_ACCESS_KEY = os.environ.get("PORCUPINE_ACCESS_KEY", "")
WHISPER_MODEL_PATH = os.environ.get("WHISPER_MODEL_PATH", "")


def load_config() -> dict:
    """Load configuration from config.json, merging with defaults."""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                user_config = json.load(f)
            return {**DEFAULT_CONFIG, **user_config}
        except json.JSONDecodeError:
            print("[WARN] config.json is corrupted, using defaults.")
            return DEFAULT_CONFIG.copy()

    # Create default config file
    save_config(DEFAULT_CONFIG)
    print(f"[INFO] Config created at {CONFIG_FILE}. Please configure API keys.")
    return DEFAULT_CONFIG.copy()


def save_config(config: dict):
    """Save configuration to config.json."""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get_api_key(config: dict) -> str:
    """Get API key from environment or config file."""
    # Priority: env var > config file
    key = OPENAI_API_KEY or config.get("api_key", "")
    if not key or key == "YOUR_API_KEY_HERE":
        return ""
    return key


# ── Feature Availability Flags ────────────────────────────────────────────────
class Features:
    """Track which optional features are available."""

    def __init__(self):
        self.voice_input = False
        self.voice_output = False
        self.tts_elevenlabs = False
        self.tts_gtts = False
        self.web_search = False
        self.whatsapp = False
        self.gui_control = False
        self.wake_word = False
        self.whisper_stt = False
        self.browser_automation = False
        self.openai = False

    def check_all(self):
        """Check which optional packages are available."""
        # Speech Recognition
        try:
            import speech_recognition
            self.voice_input = True
        except ImportError:
            pass

        # gTTS
        try:
            from gtts import gTTS
            import pygame
            self.tts_gtts = True
            self.voice_output = True
        except ImportError:
            pass

        # ElevenLabs
        try:
            from elevenlabs import generate
            self.tts_elevenlabs = True
            self.voice_output = True
        except ImportError:
            pass

        # Web Search
        try:
            from duckduckgo_search import DDGS
            self.web_search = True
        except ImportError:
            pass

        # WhatsApp
        try:
            import pywhatkit
            self.whatsapp = True
        except ImportError:
            pass

        # GUI Control
        try:
            import pyautogui
            self.gui_control = True
        except ImportError:
            pass

        # Wake Word (Porcupine)
        try:
            import pvporcupine
            self.wake_word = True
        except ImportError:
            pass

        # Whisper STT
        try:
            import faster_whisper
            self.whisper_stt = True
        except ImportError:
            pass

        # Browser Automation
        try:
            from playwright.sync_api import sync_playwright
            self.browser_automation = True
        except ImportError:
            try:
                from selenium import webdriver
                self.browser_automation = True
            except ImportError:
                pass

        # OpenAI
        try:
            import openai
            self.openai = True
        except ImportError:
            pass

    def summary(self) -> dict:
        return {
            "Voice Input": self.voice_input,
            "Voice Output": self.voice_output,
            "ElevenLabs TTS": self.tts_elevenlabs,
            "gTTS": self.tts_gtts,
            "Web Search": self.web_search,
            "WhatsApp": self.whatsapp,
            "GUI Control": self.gui_control,
            "Wake Word": self.wake_word,
            "Whisper STT": self.whisper_stt,
            "Browser Auto": self.browser_automation,
            "OpenAI": self.openai,
        }


# Global features instance
features = Features()
