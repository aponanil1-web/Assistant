"""
Infinity AI — Emotion Engine
Detects user emotions from text/voice and adjusts assistant behavior.
"""


class EmotionEngine:
    """Detects and tracks user emotional state."""

    EMOTIONS = {
        "happy": {
            "emoji": "😊",
            "color": "#00ff88",
            "energy": 0.9,
            "voice_style": "cheerful",
        },
        "neutral": {
            "emoji": "😐",
            "color": "#00ccff",
            "energy": 0.5,
            "voice_style": "calm",
        },
        "sad": {
            "emoji": "😢",
            "color": "#6688ff",
            "energy": 0.3,
            "voice_style": "gentle",
        },
        "excited": {
            "emoji": "🎉",
            "color": "#ff44ff",
            "energy": 1.0,
            "voice_style": "energetic",
        },
        "thinking": {
            "emoji": "🤔",
            "color": "#ffaa00",
            "energy": 0.6,
            "voice_style": "thoughtful",
        },
        "concerned": {
            "emoji": "😟",
            "color": "#ff4444",
            "energy": 0.4,
            "voice_style": "reassuring",
        },
    }

    # Keyword dictionaries for emotion detection (Bangla + English)
    _KEYWORDS = {
        "sad": [
            "sad", "cry", "depressed", "lonely", "hurt", "pain", "sorry", "miss",
            "দুঃখ", "কষ্ট", "কাঁদছি", "খারাপ", "মনখারাপ", "একা", "কষ্ট পাচ্ছি",
        ],
        "happy": [
            "happy", "great", "awesome", "love", "amazing", "wonderful", "good",
            "খুশি", "ভালো", "আনন্দ", "চমৎকার", "সুন্দর", "ভালোবাসি",
        ],
        "excited": [
            "wow", "incredible", "omg", "fantastic", "unbelievable", "yes",
            "অসাধারণ", "দারুণ", "দুর্দান্ত", "বাহ", "অবিশ্বাস্য",
        ],
        "thinking": [
            "how", "why", "what", "explain", "think", "consider", "maybe",
            "কিভাবে", "কেন", "কী", "বুঝিয়ে বলো", "চিন্তা", "হতে পারে",
        ],
        "concerned": [
            "worried", "afraid", "scared", "nervous", "problem", "help",
            "চিন্তিত", "ভয়", "সমস্যা", "সাহায্য", "বিপদ",
        ],
    }

    def __init__(self):
        self.current = "neutral"
        self.previous = "neutral"
        self.history: list[str] = []
        self.intensity: float = 0.5

    def detect(self, text: str) -> str:
        """Detect emotion from text input."""
        text_lower = text.lower()
        self.previous = self.current

        scores = {}
        for emotion, keywords in self._KEYWORDS.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > 0:
                scores[emotion] = score

        if scores:
            self.current = max(scores, key=scores.get)
            self.intensity = min(1.0, scores[self.current] / 3.0)
        else:
            self.current = "neutral"
            self.intensity = 0.5

        self.history.append(self.current)
        # Keep history manageable
        if len(self.history) > 50:
            self.history = self.history[-50:]

        return self.current

    def get_prompt_modifier(self) -> str:
        """Get AI prompt modifier based on current emotion."""
        modifiers = {
            "happy": "The user seems happy. Be cheerful, warm, and enthusiastic.",
            "sad": "The user seems sad or troubled. Be gentle, empathetic, and supportive.",
            "excited": "The user is excited! Match their energy and be enthusiastic.",
            "thinking": "The user is curious. Be detailed, informative, and engaging.",
            "concerned": "The user seems worried. Be calm, reassuring, and helpful.",
            "neutral": "Respond naturally and helpfully.",
        }
        return modifiers.get(self.current, "Respond naturally.")

    def get_color(self) -> str:
        """Get current emotion's UI color."""
        return self.EMOTIONS.get(self.current, self.EMOTIONS["neutral"])["color"]

    def get_emoji(self) -> str:
        """Get current emotion's emoji."""
        return self.EMOTIONS.get(self.current, self.EMOTIONS["neutral"])["emoji"]

    def get_voice_style(self) -> str:
        """Get voice style for current emotion."""
        return self.EMOTIONS.get(self.current, self.EMOTIONS["neutral"])["voice_style"]

    def display(self) -> str:
        """Get display string for terminal."""
        e = self.EMOTIONS.get(self.current, self.EMOTIONS["neutral"])
        return f"{e['emoji']} [{self.current.upper()}]"
