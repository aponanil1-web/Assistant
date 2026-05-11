"""
Infinity AI — Animations for holographic UI.
"""
import math, random
from PyQt6.QtGui import QColor


class Particle:
    def __init__(self, x, y, color=None):
        self.x, self.y = x, y
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = random.uniform(-1.5, -0.3)
        self.size = random.uniform(1, 4)
        self.life = random.uniform(0.5, 1.0)
        self.decay = random.uniform(0.002, 0.008)
        self.color = color or QColor(0, 200, 255, 180)
        self.phase = random.uniform(0, math.pi * 2)
        self.opacity = 1.0

    def update(self):
        self.x += self.vx + math.sin(self.phase) * 0.3
        self.y += self.vy
        self.phase += 0.05
        self.life -= self.decay
        self.opacity = max(0, self.life)

    @property
    def is_alive(self):
        return self.life > 0


class ParticleSystem:
    def __init__(self, max_p=100):
        self.particles = []
        self.max_p = max_p
        self._base = QColor(0, 200, 255)

    def emit(self, x, y, count=3, color=None):
        for _ in range(count):
            if len(self.particles) < self.max_p:
                c = color or QColor(
                    max(0,min(255,self._base.red()+random.randint(-20,20))),
                    max(0,min(255,self._base.green()+random.randint(-20,20))),
                    max(0,min(255,self._base.blue()+random.randint(-20,20))),
                    random.randint(100, 220))
                self.particles.append(Particle(x+random.uniform(-20,20), y+random.uniform(-10,10), c))

    def update(self):
        for p in self.particles: p.update()
        self.particles = [p for p in self.particles if p.is_alive]

    def set_color(self, color):
        self._base = color

    def clear(self):
        self.particles.clear()


class PulseAnimation:
    def __init__(self, mn=0.3, mx=1.0, speed=0.03):
        self.mn, self.mx, self.speed, self._phase = mn, mx, speed, 0.0

    def update(self):
        self._phase += self.speed
        v = (math.sin(self._phase) + 1) / 2
        return self.mn + v * (self.mx - self.mn)


class ScanLineAnimation:
    def __init__(self, height=400, speed=2.0):
        self.height, self.speed, self._y = height, speed, 0.0

    def update(self):
        self._y += self.speed
        if self._y > self.height: self._y = 0

    @property
    def y(self): return self._y

    @property
    def opacity(self):
        if self._y < 30: return self._y / 30
        if self._y > self.height - 30: return (self.height - self._y) / 30
        return 1.0


class OrbitalAnimation:
    def __init__(self, radius=10, speed=0.03):
        self.radius, self.speed, self._angle = radius, speed, 0.0

    def update(self):
        self._angle += self.speed

    def get_position(self):
        return (self.radius * math.cos(self._angle), self.radius * math.sin(self._angle))
