"""
Infinity AI — WhatsApp Controller
Automates WhatsApp Web messaging.
"""

import datetime


class WhatsAppController:
    """Automates WhatsApp messaging via pywhatkit."""

    def __init__(self, wait_time: int = 15):
        self.wait_time = wait_time
        self.available = False
        self._check_availability()

    def _check_availability(self):
        try:
            import pywhatkit
            self.pywhatkit = pywhatkit
            self.available = True
        except ImportError:
            self.available = False

    def send_message(self, phone: str, message: str, wait: int = None) -> str:
        """Send a WhatsApp message to a phone number."""
        if not self.available:
            return "❌ pywhatkit not installed. Run: pip install pywhatkit"

        wait = wait or self.wait_time

        # Ensure phone number starts with +
        if not phone.startswith("+"):
            phone = f"+{phone}"

        try:
            now = datetime.datetime.now()
            hour = now.hour
            minute = now.minute + 1
            if minute >= 60:
                minute = 0
                hour = (hour + 1) % 24

            self.pywhatkit.sendwhatmsg(phone, message, hour, minute, wait_time=wait)
            return f"✅ WhatsApp message sent to {phone}"
        except Exception as e:
            return f"❌ WhatsApp error: {e}"

    def send_to_group(self, group_id: str, message: str) -> str:
        """Send a message to a WhatsApp group."""
        if not self.available:
            return "❌ pywhatkit not installed."

        try:
            now = datetime.datetime.now()
            hour = now.hour
            minute = now.minute + 1
            if minute >= 60:
                minute = 0
                hour = (hour + 1) % 24

            self.pywhatkit.sendwhatmsg_to_group(group_id, message, hour, minute)
            return f"✅ Message sent to group."
        except Exception as e:
            return f"❌ Group message error: {e}"
