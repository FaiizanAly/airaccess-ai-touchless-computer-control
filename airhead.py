"""Estimate orientation from mirrored Face Mesh landmarks and calibrate the pointer."""
from dataclasses import dataclass
from math import atan2, degrees, dist, isfinite
from statistics import median

from core import Pointer
from airclick import Blink, ACTIONS
from airtype import key_at

MARKS = (234, 454, 10, 152, 33, 263, 1)
STEPS = ('Face forward', 'Turn left', 'Turn right', 'Tilt up', 'Tilt down')


@dataclass(frozen=True)
class Pose:
    yaw: float
    pitch: float
    center: tuple
    width: float


def estimate(points, width, height):
    if len(points) < 468:
        return None
    for i in MARKS:
        p = points[i]
        if not (0 < p.x < 1 and 0 < p.y < 1 and isfinite(p.z)):
            return None
    left, right = sorted((points[234], points[454]), key=lambda p: p.x)
    top, bottom = points[10], points[152]
    span = right.x - left.x
    tall = bottom.y - top.y
    if span * width < 55 or tall * height < 65:
        return None
    if abs(left.y - right.y) * height > .45 * span * width:
        return None
    # Face Mesh depth uses image-width units. Compare depths at opposite
    # sides of the face so a sideways shift alone does not steer the cursor.
    yaw = degrees(atan2(right.z - left.z, span))
    pitch = degrees(atan2((bottom.z - top.z) * width, tall * height))
    if abs(yaw) > 48 or abs(pitch) > 48:
        return None
    center = ((left.x + right.x) / 2, (top.y + bottom.y) / 2)
    return Pose(yaw, pitch, center, span)


def face_sample(faces, width, height):
    if not faces:
        return None, 'No face'
    if len(faces) != 1:
        return None, 'Multiple faces'
    pose = estimate(faces[0].landmark, width, height)
    return pose, 'One face' if pose else 'Unclear face'


def map_angle(angle, neutral, low, high, sensitivity, dead):
    offset = angle - neutral
    if abs(offset) <= dead:
        return .5
    limit = high - neutral if offset > 0 else neutral - low
    travel = (abs(offset) - dead) / (limit - dead)
    return .5 + (.5 if offset > 0 else -.5) * min(1, travel * sensitivity)


class Calibration:
    def __init__(self, neutral_only=False):
        self.neutral_only = neutral_only
        self.poses = []
        self.samples = []
        self.start = None

    def retry(self, step, elapsed, reason):
        if elapsed >= 7:
            raise ValueError(reason)
        self.samples.clear()
        return f'{step} - retry hold'

    def collect(self, pose, now, dead):
        if self.start is None:
            self.start = now
        elapsed = now - self.start
        step = STEPS[len(self.poses)]
        if elapsed < 2:
            return f'{step} gently  {2-elapsed:.1f}s'
        self.samples.append((pose.yaw, pose.pitch))
        if len(self.samples) < 12:
            return f'{step} - hold  {len(self.samples)}/12'

        axes = list(zip(*self.samples))
        # Ignore one outlier at each end. Retry if the rest are still moving.
        if any(sorted(axis)[-2] - sorted(axis)[1] > 4 for axis in axes):
            return self.retry(step, elapsed, 'Unsteady sample')
        yaw, pitch = map(median, axes)
        if self.poses:
            x, y = self.poses[0]
            distance = (x-yaw, yaw-x, y-pitch, pitch-y)[len(self.poses)-1]
            if distance < dead + 2:
                return self.retry(step, elapsed, 'Range too small or reversed')
        if self.neutral_only:
            # Starting ranges are adjustable through the two sensitivity settings.
            self.poses = [(yaw, pitch), (yaw-12, pitch), (yaw+12, pitch),
                          (yaw, pitch-10), (yaw, pitch+10)]
            self.samples.clear()
            return 'Neutral set'
        self.poses.append((yaw, pitch))
        self.samples.clear()
        self.start = None
        if len(self.poses) < len(STEPS):
            return STEPS[len(self.poses)]
        return 'Calibrated'


class HeadPointer(Pointer):
    def __init__(self, settings):
        self.eyes = Blink(settings)
        self.blink = False
        self.action = 'left'
        self.profile = None
        self.calibration = None
        super().__init__(settings)

    @property
    def selection(self):
        if self.blink:
            return 'Blink'
        return self.dwell_label if self.dwell else 'Move only'

    def reset(self):
        super().reset()
        self.eyes.reset()
        self.eye_setup = None
        self.stable = None
        self.locked = None
        self.menu_choice = None
        self.previous = None
        self.calibration = None
        self.gesture = 'Find one face'
        self.direction = 'Neutral'
        self.progress = 0
        self.origin = None
        self.armed = False
        self.cooldown = 0

    def continuous(self, pose):
        old = self.previous
        if old is None:
            return True
        return (dist(old.center, pose.center) < .55 * old.width
                and .65 < pose.width / old.width < 1.55
                and abs(old.yaw - pose.yaw) < 22 and abs(old.pitch - pose.pitch) < 22)

    def track(self, pose, now):
        self.previous = pose
        self.last_seen = now
        settings = self.settings
        if self.calibration:
            self.gesture = self.calibration.collect(pose, now, settings.dead_zone)
            if len(self.calibration.poses) == len(STEPS):
                self.profile = self.calibration.poses
                self.calibration = None
            return
        if not self.profile:
            self.gesture = 'N Quick / C Full'
            return
        center, left, right, up, down = self.profile
        x = map_angle(pose.yaw, center[0], left[0], right[0], settings.head_x, settings.dead_zone)
        y = map_angle(pose.pitch, center[1], up[1], down[1], settings.head_y, settings.dead_zone)
        horizontal = 'Left' if x < .5 else 'Right' if x > .5 else ''
        vertical = 'Up' if y < .5 else 'Down' if y > .5 else ''
        self.direction = (horizontal + ' ' + vertical).strip() or 'Neutral'
        self.gesture = self.direction
        self.target = (x, y)
        self.move(self.target)
        if self.open_since is None:
            self.open_since = now
            self.origin = self.position
        self.ready = now - self.open_since >= .3
        # A stationary startup pose must never click or type a key.
        if dist(self.origin, self.position) > max(.04, 2 * settings.dwell_radius):
            self.armed = True

    def click(self, now):
        if not self.armed or not self.ready:
            self.gesture = 'Move to enable dwell'
            return None
        if now < self.cooldown:
            self.gesture = 'Cooldown'
            return None
        action = self.dwell_click(now, self.settings.dwell_radius)
        if action:
            self.origin = self.position
            self.armed = False
            self.anchor = None
            self.progress = 0
        return action

    def choose_action(self, now):
        x = self.position[0]
        choice = ACTIONS[min(2, int(x * 3))]
        if choice != self.menu_choice:
            self.menu_choice = choice
            self.menu_start = now
        self.progress = min(1, (now - self.menu_start) / self.settings.dwell_seconds)
        return choice if self.progress >= 1 else None

    def blink_action(self, values, now, previous, typing):
        event = self.eyes.update(values, now)
        if event == 'unreliable':
            raise ValueError('Eyes unreliable')
        if event == 'prolonged' and self.settings.pause_closed:
            raise ValueError('Closed - paused')

        # Freeze the last open-eye point through closure and reopening.
        if self.eyes.closed_since is not None or self.eyes.uncertain is not None:
            if self.locked is None and previous is not None:
                self.locked = previous
                self.accept = self.stable is not None and now - self.stable_since >= .18
        if self.locked is not None:
            if dist(self.target, self.locked) > .065:
                self.accept = False
            if typing:
                gap = self.settings.key_gap
                locked_key = key_at(self.locked, gap)
                if key_at(self.position, gap) != locked_key or key_at(self.target, gap) != locked_key:
                    self.accept = False
            self.position = self.locked
            if self.eyes.closed_since is not None or self.eyes.uncertain is not None:
                return None
            self.locked = self.stable = None
            if event == 'intentional':
                if self.accept and self.ready:
                    return 'left' if typing else self.action
                self.eyes.status = 'Moved - cancelled'
        if self.stable is None or dist(self.position, self.stable) > .025:
            self.stable = self.position
            self.stable_since = now
        return None
