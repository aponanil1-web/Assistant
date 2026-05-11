"""
Infinity AI — Main Assistant Orchestrator
Coordinates all subsystems: voice, AI, commands, UI state.
"""

import sys
import time
import threading

from core.state_manager import StateManager, SystemState
from core.emotion_engine import EmotionEngine
from core.command_router import CommandRouter
from ai.chat_agent import ChatAgent
from ai.memory import ConversationMemory
from voice.speech_to_text import SpeechToText
from voice.text_to_speech import TextToSpeech
from voice.audio_manager import AudioManager
from automation.pc_control import PCController
from automation.whatsapp import WhatsAppController
from automation.browser_control import BrowserController
from tools.web_search import WebSearcher
from tools.utils import SelfUpgrader, FileManager
from config.settings import load_config, get_api_key, features


class InfinityAssistant:
    """Main assistant orchestrator — ties everything together."""

    def __init__(self):
        # Load config
        self.config = load_config()
        self.name = self.config.get("assistant_name", "Infinity")
        self.lang = self.config.get("language", "bn")

        # Check features
        features.check_all()

        # Core systems
        self.state = StateManager()
        self.emotion = EmotionEngine()
        self.memory = ConversationMemory(max_messages=self.config.get("max_memory_messages", 30))

        # Voice
        self.stt = SpeechToText(lang=self.lang)
        self.tts = TextToSpeech(lang=self.lang)
        self.audio = AudioManager()

        # Automation
        self.pc = PCController()
        self.fm = FileManager()
        self.wa = WhatsAppController(wait_time=self.config.get("whatsapp_wait_time", 15))
        self.browser = BrowserController()
        self.searcher = WebSearcher(max_results=self.config.get("search_max_results", 5))
        self.upgrader = SelfUpgrader()

        # Command router
        self.router = CommandRouter(
            pc_controller=self.pc,
            file_manager=self.fm,
            whatsapp_controller=self.wa,
            web_searcher=self.searcher,
            upgrader=self.upgrader,
        )

        # AI Brain
        api_key = get_api_key(self.config)
        self.brain = ChatAgent(
            api_key=api_key,
            emotion_engine=self.emotion,
            memory=self.memory,
            lang=self.lang,
            name=self.name,
        )

        # Go online
        self.state.state = SystemState.ONLINE

    def process_input(self, user_input: str) -> str:
        """Process text input and return response."""
        user_input = user_input.strip()
        if not user_input:
            return ""

        # Detect emotion
        emotion = self.emotion.detect(user_input)
        self.state.current_emotion = emotion

        # Check for quit commands
        quit_words = ["quit", "exit", "বের হও", "থামো", "শেষ করো", "বন্ধ করো নিজেকে"]
        if user_input.lower() in quit_words:
            bye = ("আল্লাহ হাফেজ! আবার দেখা হবে! 👋" if self.lang == "bn"
                   else "Goodbye! See you soon! 👋")
            return bye

        # Check for memory clear
        clear_words = ["clear", "memory clear", "ভুলে যাও", "মেমোরি মুছো"]
        if user_input.lower() in clear_words:
            self.memory.clear()
            return ("মেমোরি মুছে ফেলেছি! আগের কথোপকথন ভুলে গেছি।" if self.lang == "bn"
                    else "Memory cleared! I've forgotten our previous conversation.")

        # Try local command first
        self.state.state = SystemState.EXECUTING
        local_result = self.router.route(user_input)
        if local_result:
            self.state.state = SystemState.ONLINE
            return local_result

        # Fall back to AI
        self.state.state = SystemState.THINKING
        response = self.brain.think(user_input)
        self.state.state = SystemState.ONLINE
        return response

    def listen_and_process(self) -> str:
        """Listen via microphone and process."""
        self.state.state = SystemState.LISTENING
        text = self.stt.listen()
        if text:
            return self.process_input(text)
        self.state.state = SystemState.ONLINE
        return ""

    def speak(self, text: str):
        """Speak text using TTS."""
        self.state.state = SystemState.SPEAKING
        self.tts.speak(text, emotion=self.emotion.get_voice_style())
        self.state.state = SystemState.ONLINE

    def get_greeting(self) -> str:
        """Get greeting message."""
        if self.lang == "bn":
            return f"আসসালামু আলাইকুম! আমি {self.name}। আজ আমি আপনাকে কীভাবে সাহায্য করতে পারি?"
        return f"Hello! I'm {self.name}. How can I help you today?"

    def get_features_status(self) -> dict:
        """Get feature availability status."""
        return features.summary()

    def run_cli(self):
        """Run in CLI mode (no GUI)."""
        print(f"\n{'='*50}")
        print(f"  🤖 {self.name} AI Assistant — Online")
        print(f"{'='*50}")

        status = self.get_features_status()
        for feature, available in status.items():
            icon = "✅" if available else "❌"
            print(f"   {icon} {feature}")

        print(f"\n   Type your message, 'voice' for mic, 'quit' to exit")
        print(f"{'='*50}\n")

        greeting = self.get_greeting()
        print(f"🤖 {greeting}\n")
        self.speak(greeting)

        while True:
            try:
                if self.config.get("emotion_enabled"):
                    print(f"{self.emotion.display()} ", end="")

                user_input = input("You: ").strip()
                if not user_input:
                    continue

                if user_input.lower() == "voice":
                    response = self.listen_and_process()
                else:
                    response = self.process_input(user_input)

                if response:
                    print(f"\n🤖 {self.name}: {response}\n")
                    self.speak(response)

                    # Check for exit
                    if user_input.lower() in ["quit", "exit", "বের হও", "থামো"]:
                        sys.exit(0)

            except KeyboardInterrupt:
                print("\n\nInterrupted. Goodbye!")
                break
            except Exception as e:
                print(f"\n[Error] {e}")
