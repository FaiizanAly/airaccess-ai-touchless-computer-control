"""Keyboard geometry, editing and selection without camera or Windows dependencies."""

from math import dist

from airclick import adaptive_delay

ROWS = [
    ["Tab", *"1234567890-="],
    list("QWERTYUIOP[]"),
    ["Caps", *"ASDFGHJKL;'"],
    ["Shift", *"ZXCVBNM,./", "\\"],
    ["Space", "Left", "Right", "Backspace", "Delete", "Enter", "Clear"],
]
WIDTHS = {"Space": 3, "Backspace": 2, "Delete": 1.5, "Enter": 1.5, "Clear": 1.5}
SHIFTED = dict(zip("1234567890-=[];',./\\", '!@#$%^&*()_+{}:"<>?|'))
REPEAT = {"Backspace", "Delete", "Left", "Right"}


def keys(gap=0.008):
    for row, labels in enumerate(ROWS):
        unit = 0.96 / sum(WIDTHS.get(label, 1) for label in labels)
        x = 0.02
        y = 0.20 + row * 0.15
        for label in labels:
            width = unit * WIDTHS.get(label, 1)
            yield label, x, y, x + width - gap, 0.20 + (row + 1) * 0.15 - gap
            x += width


def key_at(point, gap=0.008):
    if point is None:
        return None
    x, y = point
    for label, left, top, right, bottom in keys(gap):
        if left <= x < right and top <= y < bottom:
            return label
    return None


class Keyboard:
    def __init__(self, settings):
        self.settings = settings
        self.text = ''
        self.cursor = 0
        self.reset()

    def reset(self):
        self.shift = self.caps = False
        self.selected = None
        self.started = None
        self.progress = 0
        self.last_dwell = None
        self.cooldown = 0
        self.repeat_at = None
        self.flash_until = 0

    def label(self, key):
        if len(key) == 1 and key.isalpha():
            return key.upper() if self.shift != self.caps else key.lower()
        return SHIFTED.get(key, key) if self.shift else key

    def press(self, key, send=None):
        if key == 'Shift':
            self.shift = not self.shift
        elif key == 'Caps':
            self.caps = not self.caps
        elif key == 'Clear' and send:
            return False
        else:
            value = self.label(key)
            self.shift = False
            if send:
                return send(value)
            self.edit(value)
        return True

    def edit(self, value):
        before, after = self.text[:self.cursor], self.text[self.cursor:]
        if value == 'Left':
            self.cursor = max(0, self.cursor - 1)
            return
        if value == 'Right':
            self.cursor = min(len(self.text), self.cursor + 1)
            return
        if value == 'Clear':
            before = after = ''
        elif value == 'Backspace':
            before = before[:-1]
        elif value == 'Delete':
            after = after[1:]
        else:
            before += {'Space': ' ', 'Enter': '\n', 'Tab': '\t'}.get(value, value)
        self.text = before + after
        self.cursor = len(before)

    def select(self, point, action, now, dwell=False, ready=True, adaptive=False):
        """Accept a normalized point and a tap or hold from any input source."""
        key = key_at(point, self.settings.key_gap)
        if key != self.selected:
            self.selected = key
            self.started = self.repeat_at = None
            if key and key != self.last_dwell:
                self.last_dwell = None
            self.progress = 0
        if not key:
            return None
        if dwell:
            if not ready or now < self.cooldown:
                self.started = None
                self.progress = 0
            elif key != self.last_dwell:
                if self.started is None or (adaptive and dist(point, self.anchor) > self.settings.dwell_radius):
                    self.started = now
                    self.anchor = point
                    self.delay = self.settings.dwell_seconds
                if adaptive:
                    self.delay = adaptive_delay(self.settings, self.delay, self.anchor, point)
                self.progress = min(1, (now - self.started) / self.delay)
                if self.progress >= 1:
                    self.cooldown = now + self.settings.cooldown
                    self.last_dwell = key
                    return key
        elif action == 'left':
            return key
        elif action == 'down':
            self.repeat_at = now + 0.45
            return key
        elif action == 'held' and key in REPEAT and self.repeat_at is not None:
            if now >= self.repeat_at:
                self.repeat_at = now + 0.18
                return key
        else:
            self.repeat_at = None


