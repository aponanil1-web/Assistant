"""
Infinity AI — Holographic UI (PyQt6)
Futuristic animated face with particles, scanning lines, and emotion-reactive visuals.
"""
import math, sys, random
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel, QFrame, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal, QRectF, QPointF
from PyQt6.QtGui import (QPainter, QColor, QFont, QPen, QBrush, QLinearGradient,
    QRadialGradient, QPainterPath, QFontDatabase)
from ui.animations import ParticleSystem, PulseAnimation, ScanLineAnimation, OrbitalAnimation


class AssistantWorker(QThread):
    """Background thread for processing user input."""
    finished = pyqtSignal(str)
    def __init__(self, assistant, text):
        super().__init__()
        self.assistant = assistant
        self.text = text
    def run(self):
        try:
            result = self.assistant.process_input(self.text)
            self.finished.emit(result)
        except Exception as e:
            self.finished.emit(f"Error: {e}")


class HologramFace(QWidget):
    """The animated holographic face widget."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 350)
        self._state = "ONLINE"
        self._emotion_color = QColor(0, 200, 255)
        self._particles = ParticleSystem(80)
        self._pulse = PulseAnimation(0.4, 1.0, 0.025)
        self._scan = ScanLineAnimation(350, 1.5)
        self._left_eye = OrbitalAnimation(4, 0.04)
        self._right_eye = OrbitalAnimation(4, -0.03)
        self._mouth_phase = 0.0
        self._is_speaking = False
        self._glow = 0.5
        self._ring_angle = 0.0
        timer = QTimer(self)
        timer.timeout.connect(self._tick)
        timer.start(30)

    def set_state(self, state):
        self._state = state
        self._is_speaking = state == "SPEAKING"

    def set_emotion_color(self, color_hex):
        self._emotion_color = QColor(color_hex)
        self._particles.set_color(self._emotion_color)

    def _tick(self):
        self._glow = self._pulse.update()
        self._scan.update()
        self._left_eye.update()
        self._right_eye.update()
        self._ring_angle += 0.8
        self._mouth_phase += 0.15 if self._is_speaking else 0.02
        self._particles.update()
        cx, cy = self.width()//2, self.height()//2
        if random.random() < 0.3:
            self._particles.emit(cx + random.randint(-80,80), cy + random.randint(-60,100), 1)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w//2, h//2 - 10
        # Background
        p.fillRect(0, 0, w, h, QColor(8, 10, 18))
        # Outer glow
        grad = QRadialGradient(cx, cy, 180)
        c = self._emotion_color
        grad.setColorAt(0, QColor(c.red(), c.green(), c.blue(), int(35*self._glow)))
        grad.setColorAt(1, QColor(0,0,0,0))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QPointF(cx, cy), 180, 180)
        # Rotating rings
        p.save()
        p.translate(cx, cy)
        for i, (r, sp) in enumerate([(120,1),( 100,-0.7),(140,0.5)]):
            angle = self._ring_angle * sp
            p.save()
            p.rotate(angle)
            alpha = int(40 * self._glow)
            pen = QPen(QColor(c.red(), c.green(), c.blue(), alpha), 1)
            pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            p.drawEllipse(QPointF(0,0), r, r * 0.35)
            p.restore()
        p.restore()
        # Face outline (hexagonal)
        self._draw_face_outline(p, cx, cy, c)
        # Eyes
        self._draw_eyes(p, cx, cy, c)
        # Mouth
        self._draw_mouth(p, cx, cy + 45, c)
        # Scan line
        sy = self._scan.y
        sa = self._scan.opacity
        scanPen = QPen(QColor(c.red(), c.green(), c.blue(), int(60*sa)), 1)
        p.setPen(scanPen)
        p.drawLine(cx - 100, int(cy - 80 + sy), cx + 100, int(cy - 80 + sy))
        # Particles
        for pt in self._particles.particles:
            pc = pt.color
            pc.setAlpha(int(pt.opacity * 200))
            p.setBrush(QBrush(pc))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(pt.x, pt.y), pt.size, pt.size)
        # State label
        font = QFont("Consolas", 9)
        p.setFont(font)
        p.setPen(QColor(c.red(), c.green(), c.blue(), 180))
        p.drawText(QRectF(0, h-30, w, 25), Qt.AlignmentFlag.AlignCenter, f"⟨ {self._state} ⟩")
        p.end()

    def _draw_face_outline(self, p, cx, cy, c):
        path = QPainterPath()
        pts = []
        for i in range(6):
            a = math.radians(60 * i - 90)
            rx, ry = 70, 85
            pts.append(QPointF(cx + rx * math.cos(a), cy + ry * math.sin(a)))
        path.moveTo(pts[0])
        for pt in pts[1:]:
            path.lineTo(pt)
        path.closeSubpath()
        pen = QPen(QColor(c.red(), c.green(), c.blue(), int(100*self._glow)), 2)
        p.setPen(pen)
        p.setBrush(QColor(c.red(), c.green(), c.blue(), 8))
        p.drawPath(path)

    def _draw_eyes(self, p, cx, cy, c):
        lx, rx_pos = cx - 28, cx + 28
        ey = cy - 15
        lo = self._left_eye.get_position()
        ro = self._right_eye.get_position()
        for ex, eo in [(lx, lo), (rx_pos, ro)]:
            # Eye socket glow
            grad = QRadialGradient(ex, ey, 18)
            grad.setColorAt(0, QColor(c.red(), c.green(), c.blue(), 40))
            grad.setColorAt(1, QColor(0,0,0,0))
            p.setBrush(QBrush(grad))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(ex, ey), 18, 12)
            # Iris
            ix, iy = ex + eo[0], ey + eo[1]
            igrad = QRadialGradient(ix, iy, 8)
            igrad.setColorAt(0, QColor(255,255,255,220))
            igrad.setColorAt(0.4, QColor(c.red(), c.green(), c.blue(), 200))
            igrad.setColorAt(1, QColor(c.red()//2, c.green()//2, c.blue()//2, 100))
            p.setBrush(QBrush(igrad))
            p.drawEllipse(QPointF(ix, iy), 8, 8)
            # Pupil
            p.setBrush(QColor(10, 12, 20, 230))
            p.drawEllipse(QPointF(ix, iy), 3, 3)
            # Highlight
            p.setBrush(QColor(255,255,255,180))
            p.drawEllipse(QPointF(ix - 2, iy - 2), 1.5, 1.5)

    def _draw_mouth(self, p, cx, cy, c):
        amp = 6 * abs(math.sin(self._mouth_phase)) if self._is_speaking else 1
        path = QPainterPath()
        path.moveTo(cx - 25, cy)
        for x in range(-25, 26):
            y_off = amp * math.sin((x + 25) * math.pi / 50)
            path.lineTo(cx + x, cy + y_off)
        pen = QPen(QColor(c.red(), c.green(), c.blue(), int(180*self._glow)), 2)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
        if self._is_speaking:
            path2 = QPainterPath()
            path2.moveTo(cx - 20, cy + 2)
            for x in range(-20, 21):
                y_off = amp * 0.5 * math.sin((x+20) * math.pi/40 + 1)
                path2.lineTo(cx + x, cy + 2 + y_off)
            pen2 = QPen(QColor(c.red(), c.green(), c.blue(), int(80*self._glow)), 1)
            p.setPen(pen2)
            p.drawPath(path2)
