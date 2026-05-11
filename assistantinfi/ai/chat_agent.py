"""
Infinity AI — Chat Agent
The AI brain powered by OpenAI GPT API.
"""

import json
from core.emotion_engine import EmotionEngine
from ai.prompt_templates import get_system_prompt
from ai.memory import ConversationMemory


class ChatAgent:
    """AI chat agent powered by OpenAI GPT."""

    def __init__(self, api_key: str, emotion_engine: EmotionEngine,
                 memory: ConversationMemory, lang: str = "bn",
                 name: str = "Infinity"):
        self.api_key = api_key
        self.emotion = emotion_engine
        self.memory = memory
        self.lang = lang
        self.name = name
        self.client = None
        self.model = "gpt-4o-mini"
        self._init_client()

    def _init_client(self):
        """Initialize the OpenAI client."""
        if not self.api_key:
            print("[AI] No API key provided. AI responses disabled.")
            return

        try:
            import openai
            self.client = openai.OpenAI(api_key=self.api_key)
            self.available = True
        except ImportError:
            # Try anthropic as fallback
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=self.api_key)
                self.model = "claude-sonnet-4-20250514"
                self.available = True
                self._use_anthropic = True
            except ImportError:
                print("[AI] Neither openai nor anthropic packages installed.")
                self.available = False
                self._use_anthropic = False
                return

        if not hasattr(self, '_use_anthropic'):
            self._use_anthropic = False

    def think(self, user_message: str) -> str:
        """Process user message and return AI response."""
        if not self.client:
            return self._fallback_response(user_message)

        # Detect emotion and get modifier
        emotion = self.emotion.detect(user_message)
        emotion_hint = self.emotion.get_prompt_modifier()

        # Add to memory
        self.memory.add("user", user_message)

        # Build system prompt
        system_prompt = get_system_prompt(self.name, self.lang)
        system_prompt += f"\n\nEmotion context: {emotion_hint}"

        try:
            if self._use_anthropic:
                return self._think_anthropic(system_prompt, user_message)
            else:
                return self._think_openai(system_prompt, user_message)
        except Exception as e:
            error_msg = f"Error: {e}"
            print(f"[AI] {error_msg}")
            return self._fallback_response(user_message)

    def _think_openai(self, system_prompt: str, user_message: str) -> str:
        """Get response from OpenAI API."""
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(self.memory.get_messages())

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7,
            )
            reply = response.choices[0].message.content
            self.memory.add("assistant", reply)
            return reply
        except Exception as e:
            if "authentication" in str(e).lower() or "api key" in str(e).lower():
                return "API key is invalid. Please check your configuration."
            if "rate" in str(e).lower():
                return "Rate limit reached. Please wait a moment."
            raise

    def _think_anthropic(self, system_prompt: str, user_message: str) -> str:
        """Get response from Anthropic Claude API."""
        messages = self.memory.get_messages()

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                system=system_prompt,
                messages=messages,
            )
            reply = response.content[0].text
            self.memory.add("assistant", reply)
            return reply
        except Exception as e:
            if "authentication" in str(e).lower():
                return "API key is invalid. Please check your configuration."
            raise

    def _fallback_response(self, user_message: str) -> str:
        """Provide a basic response when AI is unavailable."""
        t = user_message.lower()

        if any(w in t for w in ["hello", "hi", "হ্যালো", "হাই", "আসসালামু"]):
            return ("ওয়ালাইকুম আসসালাম! কিন্তু AI এখন অফলাইন। API key চেক করুন।"
                    if self.lang == "bn" else
                    "Hello! But AI is currently offline. Please check your API key.")

        return ("দুঃখিত, AI এখন কাজ করছে না। config.json এ API key সেট করুন।"
                if self.lang == "bn" else
                "Sorry, AI is currently offline. Please set your API key in config.")

    def clear_memory(self) -> str:
        """Clear conversation memory."""
        self.memory.clear()
        return ("মেমোরি মুছে ফেলেছি!" if self.lang == "bn"
                else "Memory cleared!")
