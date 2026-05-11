"""
Infinity AI — Main Holographic UI Window
The complete desktop application window with holographic face, chat, and controls.
"""
import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel, QFrame,
    QGraphicsDropShadowEffect, QScrollArea)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPalette, QBrush
from ui.hologram_face import HologramFace, AssistantWorker


STYLE = """
QMainWindow { background-color: #060812; }
QWidget#central { background-color: #060812; }
QFrame#chatFrame {
    background-color: rgba(10, 14, 30, 220);
    border: 1px solid rgba(0, 200, 255, 40);
    border-radius: 12px;
}
QTextEdit#chatLog {
    background-color: transparent;
    color: #d0e8ff;
    border: none;
    font-family: 'Segoe UI', 'Noto Sans Bengali', sans-serif;
    font-size: 13px;
    padding: 10px;
    selection-background-color: rgba(0, 200, 255, 60);
}
QLineEdit#inputField {
    background-color: rgba(15, 20, 40, 200);
    color: #e0f0ff;
    border: 1px solid rgba(0, 200, 255, 60);
    border-radius: 20px;
    padding: 10px 18px;
    font-family: 'Segoe UI', 'Noto Sans Bengali', sans-serif;
    font-size: 14px;
}
QLineEdit#inputField:focus {
    border: 1px solid rgba(0, 200, 255, 150);
}
QPushButton#sendBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(0, 150, 255, 180), stop:1 rgba(0, 220, 200, 180));
    color: white;
    border: none;
    border-radius: 20px;
    padding: 10px 22px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton#sendBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(0, 180, 255, 220), stop:1 rgba(0, 255, 220, 220));
}
QPushButton#sendBtn:pressed { padding: 11px 21px; }
QPushButton#micBtn {
    background-color: rgba(255, 80, 80, 150);
    color: white; border: none; border-radius: 20px;
    padding: 10px 16px; font-size: 14px;
}
QPushButton#micBtn:hover { background-color: rgba(255, 100, 100, 200); }
QLabel#statusLabel {
    color: rgba(0, 200, 255, 150);
    font-family: 'Consolas', monospace;
    font-size: 11px;
}
QLabel#titleLabel {
    color: rgba(0, 220, 255, 200);
    font-family: 'Consolas', 'Segoe UI', sans-serif;
    font-size: 16px;
    font-weight: bold;
}
QLabel#emotionLabel {
    color: rgba(200, 220, 255, 180);
    font-size: 12px;
}
"""


class HologramUI(QMainWindow):
    """Main application window with holographic UI."""

    def __init__(self, assistant=None):
        super().__init__()
        self.assistant = assistant
        self._worker = None
        self.setWindowTitle("∞ Infinity AI Assistant")
        self.setMinimumSize(520, 750)
        self.resize(520, 800)
        self.setStyleSheet(STYLE)
        self._build_ui()
        self._connect_signals()
        # Show greeting
        if self.assistant:
            greeting = self.assistant.get_greeting()
            self._add_message("Infinity", greeting, is_bot=True)

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("central")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(16, 10, 16, 14)
        layout.setSpacing(8)

        # Title
        title = QLabel("∞  I N F I N I T Y")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Hologram face
        self.face = HologramFace()
        layout.addWidget(self.face, stretch=3)

        # Emotion + status bar
        status_row = QHBoxLayout()
        self.emotion_label = QLabel("😐 NEUTRAL")
        self.emotion_label.setObjectName("emotionLabel")
        self.status_label = QLabel("● ONLINE")
        self.status_label.setObjectName("statusLabel")
        status_row.addWidget(self.emotion_label)
        status_row.addStretch()
        status_row.addWidget(self.status_label)
        layout.addLayout(status_row)

        # Chat frame
        chat_frame = QFrame()
        chat_frame.setObjectName("chatFrame")
        chat_layout = QVBoxLayout(chat_frame)
        chat_layout.setContentsMargins(4, 4, 4, 4)
        self.chat_log = QTextEdit()
        self.chat_log.setObjectName("chatLog")
        self.chat_log.setReadOnly(True)
        chat_layout.addWidget(self.chat_log)
        layout.addWidget(chat_frame, stretch=2)

        # Input row
        input_row = QHBoxLayout()
        input_row.setSpacing(8)
        self.input_field = QLineEdit()
        self.input_field.setObjectName("inputField")
        self.input_field.setPlaceholderText("Type a message or say 'Hey Infinity'...")
        self.mic_btn = QPushButton("🎤")
        self.mic_btn.setObjectName("micBtn")
        self.mic_btn.setFixedSize(42, 42)
        self.send_btn = QPushButton("Send ➤")
        self.send_btn.setObjectName("sendBtn")
        self.send_btn.setFixedHeight(42)
        input_row.addWidget(self.mic_btn)
        input_row.addWidget(self.input_field, stretch=1)
        input_row.addWidget(self.send_btn)
        layout.addLayout(input_row)

        # Glow effect on chat frame
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(30)
        glow.setColor(QColor(0, 180, 255, 50))
        glow.setOffset(0, 0)
        chat_frame.setGraphicsEffect(glow)

    def _connect_signals(self):
        self.send_btn.clicked.connect(self._on_send)
        self.input_field.returnPressed.connect(self._on_send)
        self.mic_btn.clicked.connect(self._on_mic)

    def _on_send(self):
        text = self.input_field.text().strip()
        if not text:
            return
        self.input_field.clear()
        self._add_message("You", text, is_bot=False)
        self._process(text)

    def _on_mic(self):
        if not self.assistant:
            return
        self.face.set_state("LISTENING")
        self.status_label.setText("● LISTENING")
        self._add_message("System", "🎤 Listening...", is_bot=True)
        # Run STT in thread
        self._worker = AssistantWorker.__class__.__mro__[1].__subclasses__()  # placeholder
        QTimer.singleShot(100, self._do_listen)

    def _do_listen(self):
        if not self.assistant:
            return
        text = self.assistant.stt.listen()
        if text:
            self._add_message("You", text, is_bot=False)
            self._process(text)
        else:
            self._add_message("System", "Could not hear. Try again.", is_bot=True)
            self.face.set_state("ONLINE")
            self.status_label.setText("● ONLINE")

    def _process(self, text):
        if not self.assistant:
            self._add_message("Infinity", "No assistant connected.", is_bot=True)
            return
        self.face.set_state("THINKING")
        self.status_label.setText("● THINKING")
        self.send_btn.setEnabled(False)
        self._worker = AssistantWorker(self.assistant, text)
        self._worker.finished.connect(self._on_response)
        self._worker.start()

    def _on_response(self, response):
        self.send_btn.setEnabled(True)
        if not response:
            return
        # Update emotion display
        if self.assistant:
            em = self.assistant.emotion
            self.emotion_label.setText(f"{em.get_emoji()} {em.current.upper()}")
            self.face.set_emotion_color(em.get_color())
        self.face.set_state("SPEAKING")
        self.status_label.setText("● SPEAKING")
        self._add_message("Infinity", response, is_bot=True)
        # Speak in background
        if self.assistant:
            import threading
            def _speak():
                self.assistant.speak(response)
                self.face.set_state("ONLINE")
                self.status_label.setText("● ONLINE")
            threading.Thread(target=_speak, daemon=True).start()
        else:
            self.face.set_state("ONLINE")
            self.status_label.setText("● ONLINE")

    def _add_message(self, sender, text, is_bot=False):
        color = "#00ccff" if is_bot else "#88ff88"
        name_color = "#00aadd" if is_bot else "#66dd66"
        html = (f'<div style="margin:4px 0;">'
                f'<span style="color:{name_color};font-weight:bold;">{sender}:</span> '
                f'<span style="color:{color};">{text}</span></div>')
        self.chat_log.append(html)
        sb = self.chat_log.verticalScrollBar()
        sb.setValue(sb.maximum())
