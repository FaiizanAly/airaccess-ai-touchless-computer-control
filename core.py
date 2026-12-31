"""Offline landmark measurements and AirMouse gesture rules."""
from dataclasses import dataclass
from math import dist

from airtype import Keyboard, key_at
from airclick import adaptive_delay


@dataclass(frozen=True)
class Settings:
    area: float = 0.70
    sensitivity: float = 1.0
    smoothing: float = 0.35
    dwell_seconds: float = 1.2
    key_gap: float = 0.008
    keyboard_width: int = 900
    sound: bool = False
    flash: bool = True
    head_x: float = 1.0
    head_y: float = 1.0
    dead_zone: float = 1.5
    dwell_radius: float = 0.025
    cooldown: float = .6
    adaptive_extra: float = .4
    eye_close: float = .67
    blink_min: float = .38
    blink_max: float = 1.2
    pause_closed: bool = False


def map_axis(value, area=0.70, sensitivity=1.0):
    # Stretch the centre of the mirrored image across the screen.
    mapped = 0.5 + (value - 0.5) * sensitivity / area
    return max(0.0, min(1.0, mapped))


def measure_hand(points, width, height):
    def pixel(index):
        return points[index].x * width, points[index].y * height

    palm = dist(pixel(5), pixel(17))
    if palm < 20:
        return None
    # Pixel distances account for the frame's aspect ratio.
    gaps = tuple(dist(pixel(4), pixel(tip)) / palm for tip in (8, 12, 16, 20))
    return points[8].x, points[8].y, gaps


CLOSE = 0.30
OPEN = 0.48
HOLD_SECONDS = 0.45
MAX_GAP = 0.4
GESTURES = ('Left', 'Right', 'Double', 'Scroll')


class Pointer:
    def __init__(self, settings=Settings()):
        self.settings = settings
        self.dwell = False
        self.adaptive = False
        self.reset()

    @property
    def selection(self):
        if self.dwell:
            return self.dwell_label
        return 'Pinch'

    @property
    def dwell_label(self):
        name = 'Adaptive' if self.adaptive else 'Dwell'
        return f'{name} {self.settings.dwell_seconds:g}s'

    def reset(self):
        self.position = None
        self.last_seen = None
        self.ready = False
        self.open_since = None
        self.finger = None
        self.dragging = False
        self.anchor = None
        self.gesture = 'No hand'
        self.progress = 0
        self.cooldown = 0
        self.confirmed_until = 0

    def move(self, target):
        if self.position is None:
            self.position = target
        elif dist(self.position, target) > 0.003:
            # Move partway to the target each frame, ignoring tiny vibrations.
            x, y = self.position
            weight = self.settings.smoothing
            self.position = (x + weight * (target[0] - x),
                             y + weight * (target[1] - y))

    def update(self, x, y, gaps, now, typing=False):
        if self.last_seen is not None and now - self.last_seen > MAX_GAP:
            self.reset()
        self.last_seen = now
        target = tuple(map_axis(v, self.settings.area, self.settings.sensitivity)
                       for v in (x, y))
        if self.finger is not None:
            return self.continue_pinch(gaps, y, target, now, typing)

        if min(gaps) < OPEN:
            self.open_since = None
            if self.dwell and self.anchor is not None and not self.dwell_done:
                self.anchor = None
                self.progress = 0
            self.gesture = 'Open hand'
            if self.ready and not self.dwell and min(gaps) <= CLOSE:
                closed = [i for i, gap in enumerate(gaps) if gap <= CLOSE]
                self.ready = False
                if len(closed) == 1:
                    self.finger = closed[0]
                    self.started = now
                    self.scroll_y = y
                    self.gesture = GESTURES[self.finger] + ' pinch'
            return None

        self.move(target)
        if self.open_since is None:
            self.open_since = now
        if now - self.open_since >= 0.12:
            self.ready = True
        self.gesture = 'Move' if self.ready else 'Opening'
        if self.dwell and self.ready and not typing:
            return self.dwell_click(now, self.settings.dwell_radius)

    def continue_pinch(self, gaps, y, target, now, typing):
        finger = self.finger
        elapsed = now - self.started
        if gaps[finger] >= OPEN or any(g <= CLOSE for i, g in enumerate(gaps) if i != finger):
            self.finger = None
            self.gesture = 'Open hand'
            if self.dragging:
                self.dragging = False
                self.gesture = 'Drop'
                return 'up'
            if min(gaps) >= OPEN and elapsed >= 0.09 and finger != 3:
                if typing or finger != 0 or elapsed < HOLD_SECONDS:
                    self.gesture = GESTURES[finger] + ' click'
                    return ('left', 'right', 'double')[finger]
            return None

        if finger == 0 and elapsed >= HOLD_SECONDS:
            self.gesture = 'Key hold' if typing else 'Drag'
            if not self.dragging:
                self.dragging = True
                return 'down'
            if typing:
                return 'held'
            self.move(target)
        elif finger == 3 and elapsed >= 0.15:
            self.gesture = 'Scroll'
            if abs(y - self.scroll_y) >= 0.04:
                direction = 'scroll up' if y < self.scroll_y else 'scroll down'
                self.scroll_y = y
                return direction

    def dwell_click(self, now, radius=0.025):
        if now < self.cooldown:
            self.gesture = 'Cooldown'
            return None
        if self.anchor is None or dist(self.position, self.anchor) > radius:
            self.anchor = self.position
            self.started = now
            self.dwell_done = False
            self.delay = self.settings.dwell_seconds
        if self.dwell_done:
            self.gesture = 'Move to rearm'
            return None
        if self.adaptive:
            self.delay = adaptive_delay(self.settings, self.delay, self.anchor, self.position)
        remaining = self.delay - (now - self.started)
        self.progress = min(1, (now - self.started) / self.delay)
        self.gesture = f'Dwell {remaining:.1f}s'
        if remaining <= 0:
            self.cooldown = now + self.settings.cooldown
            self.progress = 0
            self.dwell_done = True
            self.gesture = 'Dwell click'
            return 'left'


def type_at(text, point):
    # Preserve the original uppercase practice helper for v0.2 callers.
    keyboard = Keyboard(Settings())
    keyboard.text = text
    keyboard.cursor = len(text)
    keyboard.caps = True
    key = key_at(point)
    if key:
        keyboard.press(key)
    return keyboard.text
