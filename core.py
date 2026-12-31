"""Gesture rules. Coordinates are fractions of the preview width and height."""
from math import dist


def map_axis(value):
    # Leave a margin so the user can reach the edges with less movement.
    return max(0.0, min(1.0, (value - 0.15) / 0.70))


class Pointer:
    def __init__(self, smoothing=0.35, dwell_seconds=None):
        self.smoothing = smoothing
        self.dwell_seconds = dwell_seconds
        self.reset()

    def reset(self):
        self.position = None
        self.ready = False
        self.pinching = False
        self.anchor = None
        self.started = None
        self.last_seen = None

    def update(self, x, y, gap, now):
        if self.last_seen is not None and now - self.last_seen > 0.4:
            self.reset()
        self.last_seen = now
        target = map_axis(x), map_axis(y)

        # Freeze the cursor during a pinch so the click lands on the target.
        if self.position is None:
            self.position = target
        if self.dwell_seconds is None:
            if gap < 0.30:
                if not self.pinching:
                    self.started = now
                    self.pinching = True
                click = self.ready and now - self.started >= 0.10
                if click:
                    self.ready = False
                return self.position, click
            if gap > 0.48:
                self.ready = True
                self.pinching = False
            if self.pinching:
                return self.position, False

        old_x, old_y = self.position
        self.position = (old_x + self.smoothing * (target[0] - old_x),
                         old_y + self.smoothing * (target[1] - old_y))
        if self.dwell_seconds is None:
            return self.position, False
        return self.position, self.dwell_click(now)

    def dwell_click(self, now):
        if self.anchor is None or dist(self.position, self.anchor) > 0.025:
            self.anchor = self.position
            self.started = now
            self.ready = True
        if self.ready and now - self.started >= self.dwell_seconds:
            self.ready = False
            return True
        return False


ROWS = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM', ['Space', 'Delete', 'Enter']]


def keys():
    for row, letters in enumerate(ROWS):
        width = 0.94 / len(letters)
        for column, letter in enumerate(letters):
            left = 0.03 + column * width
            top = 0.34 + row * 0.15
            yield letter, left, top, left + width - 0.008, top + 0.135


def type_at(text, point):
    x, y = point
    for key, left, top, right, bottom in keys():
        if left <= x <= right and top <= y <= bottom:
            if key == 'Delete':
                return text[:-1]
            return text + {'Space': ' ', 'Enter': '\n'}.get(key, key)
    return text
