"""Eye geometry and session-only blink timing. No camera or OS input here."""
from math import dist, isfinite
from statistics import median

# User's left and right in our already mirrored preview.
EYES = ((33, 160, 158, 133, 153, 144), (362, 385, 387, 263, 373, 380))
ACTIONS = ('left', 'right', 'double')


def adaptive_delay(settings, current, anchor, point):
    # More drift adds time within the chosen limit. Never shorten a hold in progress.
    drift = min(1, dist(anchor, point) / settings.dwell_radius)
    return max(current, settings.dwell_seconds + drift * settings.adaptive_extra)


def eye_ratio(points, indices, width, height):
    if not points or len(points) <= max(indices):
        return None
    pixels = []
    for i in indices:
        point = points[i]
        if point is None or not (0 < point.x < 1 and 0 < point.y < 1):
            return None
        pixels.append((point.x * width, point.y * height))
    a, b, c, d, e, f = pixels
    span = dist(a, d)
    if span < 12:
        return None
    # EAR is the average of two eyelid gaps divided by the corner-to-corner width.
    ratio = (dist(b, f) + dist(c, e)) / (2 * span)
    return ratio if .005 < ratio < .65 else None


def eye_sample(points, width, height):
    values = tuple(eye_ratio(points, eye, width, height) for eye in EYES)
    if None in values:
        return None
    left, right = [abs(points[eye[0]].x - points[eye[3]].x) for eye in EYES]
    if min(left, right) < .55 * max(left, right):
        return None
    return values


class Blink:
    def __init__(self, settings):
        self.settings = settings
        self.baseline = None
        self.minimum = settings.blink_min
        self.reset()

    def reset(self):
        self.values = None
        self.states = ('?', '?')
        self.status = 'Open eyes'
        self.duration = 0
        self.open_since = None
        self.closed_since = None
        self.reopened = None
        self.uncertain = None
        self.last = None
        self.cooldown = 0
        self.frames = 0
        self.valid = False
        self.result_until = 0

    def observe(self, values):
        self.values = values
        if not values or len(values) != 2 or not all(
                v is not None and isfinite(v) and .005 < v < .65 for v in values):
            self.values = None
            self.states = ('?', '?')
            return False
        if not self.baseline:
            self.states = ('raw', 'raw')
            return True
        states = []
        for value, normal in zip(values, self.baseline):
            fraction = value / normal
            if fraction <= self.settings.eye_close:
                states.append('shut')
            elif fraction >= self.settings.eye_close + .14:
                states.append('open')
            else:
                states.append('mid')
        self.states = tuple(states)
        return True

    def update(self, values, now):
        if not self.observe(values) or not self.baseline:
            self.reset()
            return 'unreliable'
        if self.last is not None and now - self.last > .18:
            self.reset()
            return 'unreliable'
        self.last = now
        if self.states == ('open', 'open'):
            self.uncertain = None
            return self.opened(now)
        if self.states != ('shut', 'shut'):
            if self.reopened is not None:
                self.valid = False
            self.reopened = None
            if self.uncertain is None:
                self.uncertain = now
            if now - self.uncertain > .18:
                self.reset()
                return 'unreliable'
            return None

        self.uncertain = None
        if self.closed_since is None:
            self.valid = (self.open_since is not None and now - self.open_since >= .2
                          and now >= self.cooldown)
            self.closed_since = now
            self.open_since = None
            self.frames = 0
        if self.reopened is not None:
            self.valid = False
        self.reopened = None
        self.frames += 1
        self.duration = now - self.closed_since
        self.status = 'Closed'
        if self.duration >= self.settings.blink_max:
            self.valid = False
            self.status = 'Too long'
            return 'prolonged'
        return None

    def opened(self, now):
        if self.closed_since is None:
            if self.open_since is None:
                self.open_since = now
            if now >= self.result_until:
                self.status = 'Open'
            return None
        if self.reopened is None:
            self.reopened = now
            self.duration = now - self.closed_since
            if self.duration >= self.settings.blink_max:
                self.valid = False
                self.status = 'Too long'
                return 'prolonged'
        if now - self.reopened < .09:
            return None
        self.open_since = self.reopened
        self.closed_since = self.reopened = None
        self.result_until = now + .65
        if not self.valid:
            self.status = 'Cancelled'
        elif self.duration < self.minimum or self.frames < 3:
            self.status = 'Natural'
        else:
            self.status = 'Intentional'
            self.cooldown = now + self.settings.cooldown
        return self.status.lower()


class EyeCalibration:
    def __init__(self, settings):
        self.detector = Blink(settings)
        self.open_samples = []
        self.natural = []
        self.deliberate = []
        self.start = None
        self.prompt = 'Face screen with eyes open'

    def collect(self, values, now):
        blink = self.detector
        if self.start is None:
            self.start = now
        if now - self.start > 60 or not blink.observe(values):
            raise ValueError('Eye setup failed')
        if not blink.baseline:
            if now - self.start < 1:
                return False
            self.open_samples.append(values)
            self.prompt = f'Look ahead {len(self.open_samples)}/24'
            if len(self.open_samples) == 24:
                blink.baseline = tuple(median(axis) for axis in zip(*self.open_samples))
                for axis, normal in zip(zip(*self.open_samples), blink.baseline):
                    if not .13 <= normal <= .52 or sorted(axis)[-3] - sorted(axis)[2] > .3 * normal:
                        raise ValueError('Unstable open eyes')
                self.open_samples.clear()
                self.prompt = 'Blink naturally 0/2'
            return False

        event = blink.update(values, now)
        if event in ('unreliable', 'prolonged'):
            raise ValueError('Retry eye setup')
        if len(self.natural) < 2:
            if event in ('natural', 'intentional') and blink.duration >= .04:
                self.natural.append(blink.duration)
            self.prompt = f'Blink naturally {len(self.natural)}/2'
            if len(self.natural) == 2:
                self.prompt = 'Longer blink 0/2 (rest between)'
            return False
        if event == 'intentional':
            self.deliberate.append(blink.duration)
        self.prompt = f'Longer blink {len(self.deliberate)}/2 (rest between)'
        if len(self.deliberate) < 2:
            return False
        if min(self.deliberate) - max(self.natural) < .1:
            raise ValueError('Blinks overlap')
        midpoint = (median(self.natural) + median(self.deliberate)) / 2
        blink.minimum = max(blink.minimum, max(self.natural) + .05,
                            min(midpoint, min(self.deliberate) - .04))
        return True
