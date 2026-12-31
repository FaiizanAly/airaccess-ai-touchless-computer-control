"""Control modes and Windows input, independent of the preview."""
import ctypes
import time
from threading import Lock

from airtype import Keyboard
from airclick import EyeCalibration, ACTIONS
from airhead import HeadPointer, Calibration
from core import MAX_GAP, Pointer
import windows_input

TYPING = ('Practice', 'Select target', 'System')


def screen_point(position, size):
    # Keep five pixels clear so a physical mouse can still trigger a corner stop.
    return tuple(5 + round(value * (length - 11))
                 for value, length in zip(position, size))


class Controller:
    def __init__(self, mouse, settings):
        self.mouse = mouse
        self.hand = Pointer(settings)
        self.head = HeadPointer(settings)
        self.pointer = self.hand
        self.mode = 'Preview'
        self.keyboard = Keyboard(settings)
        self.target = None
        self.target_title = ''
        self.f8_down = False
        self.held = False
        self.stopped = False
        self.lock = Lock()
        self.activation_held = False
        self.last_frame = 0

    @property
    def using_head(self):
        return self.pointer is self.head

    def release(self):
        if self.held:
            try:
                self.mouse.mouseUp()
            except self.mouse.FailSafeException:
                # At a corner PyAutoGUI refuses even mouseUp. Only release left.
                ctypes.windll.user32.mouse_event(0x0004, 0, 0, 0, 0)
                self.stopped = True
            self.held = False

    def pause(self, reason='Paused'):
        if reason != 'Mouse':
            self.head.action = 'left'
        self.mode = reason
        previous = self.head.previous
        self.pointer.reset()
        if self.using_head and reason in ('Mouse', 'System'):
            self.head.previous = previous
        self.keyboard.reset()
        self.target = None
        self.target_title = ''
        self.release()

    def ready_for_input(self):
        if not self.pointer.ready or self.pointer.open_since is None:
            return False
        if self.using_head and self.head.blink:
            eyes = self.head.eyes
            return eyes.states == ('open', 'open') and eyes.closed_since is None
        return True

    def key(self, key):
        if key == 27:
            self.stopped = True
            self.pause()
        elif key == ord('p'):
            self.pause()
        elif key == ord('h'):
            self.pause('Preview')
            self.pointer = self.hand if self.using_head else self.head
            self.pointer.reset()
            self.head.dwell = self.head.blink = self.head.adaptive = False
        elif key in (ord('c'), ord('n')) and self.using_head:
            self.pause('Calibrating')
            self.head.profile = None
            self.head.dwell = self.head.blink = self.head.adaptive = False
            self.head.calibration = Calibration(neutral_only=key == ord('n'))
        elif key == ord('e') and self.using_head:
            self.pause('Eye setup')
            self.head.blink = self.head.dwell = self.head.adaptive = False
            self.head.eyes.baseline = None
            self.head.eye_setup = EyeCalibration(self.head.settings)
        elif key == ord('b') and self.using_head:
            self.pause('Practice' if self.mode in TYPING else 'Preview')
            if self.head.profile and self.head.eyes.baseline:
                self.head.blink = not self.head.blink
                self.head.dwell = self.head.adaptive = False
            else:
                self.pause('Need N and E')
        elif key == ord('r') and self.using_head and self.head.blink:
            self.pause('Choose action')
        elif key in (49, 50, 51) and self.mode == 'Choose action':
            self.pause('Preview')
            self.head.action = ACTIONS[key - 49]
        elif key == ord('a') and (not self.using_head or self.head.profile):
            self.pause('Practice' if self.mode in TYPING else 'Preview')
            self.head.blink = False
            self.pointer.adaptive = not self.pointer.adaptive
            self.pointer.dwell = True
        elif key == ord('t') and self.using_head and not self.head.profile:
            self.pause('Calibrate first')
        elif key == ord('t'):
            self.pause('Practice')
        elif key == ord('s') and self.mode == 'Practice':
            self.pause('Select target')
        elif key == ord('d') and self.using_head:
            if self.head.profile:
                typing = self.mode in TYPING
                self.pause('Practice' if typing else 'Preview')
                self.head.dwell = typing or self.head.adaptive or not self.head.dwell
                self.head.blink = self.head.adaptive = False
        elif key == ord('d'):
            self.pause('Practice' if self.mode in TYPING else 'Preview')
            self.pointer.dwell = self.pointer.adaptive or not self.pointer.dwell
            self.pointer.adaptive = False
        elif key == ord('m') and not self.activation_held:
            # Ignore keyboard repeat if tracking is lost while M stays down.
            self.activation_held = True
            if self.mode in ('Eye setup', 'Choose action', 'Calibrating'):
                return
            if self.mode != 'Mouse' and self.ready_for_input():
                self.size = self.mouse.size()
                self.pause('Mouse')

    def update(self, hand, now):
        if self.using_head:
            return
        self.last_frame = now
        pointer = self.pointer
        stale = pointer.last_seen is not None and now - pointer.last_seen > MAX_GAP
        if hand is None or stale:
            if self.mode in ('Mouse', 'System'):
                self.pause('Tracking lost')
            else:
                pointer.reset()
                self.keyboard.reset()
            return
        if self.mode == 'System' and windows_input.focus() != self.target:
            self.pause('Focus changed')
            return
        action = pointer.update(*hand, now, typing=self.mode in TYPING)
        if self.stopped:
            return
        if self.mode in ('Practice', 'System'):
            self.type_key(action, now)
        elif self.mode == 'Mouse' and (pointer.ready or pointer.dragging or action):
            self.output(action)

    def update_head(self, pose, now, status='No face', eyes=None):
        if not self.using_head or self.stopped:
            return
        head = self.head
        self.last_frame = now
        if head.last_seen is not None and now - head.last_seen > MAX_GAP:
            pose, status = None, 'Tracking stalled'
        if pose and not head.continuous(pose):
            pose, status = None, 'Face changed'
        if pose is None:
            if self.mode in ('Calibrating', 'Eye setup', 'Choose action', 'Mouse', 'System', 'Select target'):
                self.pause(status)
            else:
                head.reset()
                self.keyboard.reset()
            head.gesture = status
            return
        if self.mode == 'System' and windows_input.focus() != self.target:
            self.pause('Focus changed')
            return
        try:
            previous = head.position
            head.track(pose, now)
            if self.mode == 'Eye setup':
                if head.eye_setup.collect(eyes, now):
                    head.eyes = head.eye_setup.detector
                    self.pause('Eyes ready')
                return
            if self.mode == 'Choose action':
                head.eyes.observe(eyes)
                if head.armed and head.ready:
                    choice = head.choose_action(now)
                    if choice:
                        self.pause('Preview')
                        head.action = choice
                else:
                    head.gesture = 'Move to start'
                return
            action = None
            if head.blink:
                action = head.blink_action(eyes, now, previous, self.mode in TYPING)
            else:
                head.eyes.observe(eyes)
        except ValueError as error:
            self.pause(str(error))
            return
        if self.mode == 'Calibrating' and head.profile:
            self.pause('Preview')
        elif self.mode in ('Practice', 'System'):
            self.type_key(action, now)
        elif self.mode == 'Mouse' and head.ready:
            if head.dwell:
                action = head.click(now)
            self.output(action)
            if action:
                head.action = 'left'
                head.confirmed_until = now + .4

    def type_key(self, action, now):
        pointer = self.pointer
        board = self.keyboard
        ready = pointer.ready and pointer.open_since is not None
        if self.using_head and not self.head.blink and not self.head.armed:
            ready = False
            pointer.gesture = 'Move to start'
        dwell = not self.head.blink if self.using_head else pointer.dwell
        key = board.select(pointer.position, action, now, dwell, ready, pointer.adaptive)
        system = self.mode == 'System'
        if not key or (system and key == 'Clear'):
            return
        if system:
            self.mouse.failSafeCheck()
        if not board.press(key, self.send if system else None):
            self.pause('Input blocked')
            return
        if board.settings.flash:
            board.flash_until = now + 0.22
        if board.settings.sound:
            import winsound
            try:
                winsound.MessageBeep()
            except RuntimeError:
                pass  # Sound may be unavailable on a muted desktop.

    def send(self, value):
        return windows_input.send_key(self.target, value)

    def output(self, action):
        self.mouse.moveTo(*screen_point(self.pointer.position, self.size))
        if action == 'down':
            self.held = True
            self.mouse.mouseDown()
        elif action == 'up':
            self.release()
        elif action == 'left':
            self.mouse.click()
        elif action == 'right':
            self.mouse.rightClick()
        elif action == 'double':
            self.mouse.doubleClick()
        elif action in ('scroll up', 'scroll down'):
            self.mouse.scroll(1 if action == 'scroll up' else -1)

    def check_safety(self, key_state, now):
        if not key_state(ord('M')) & 0x8000:
            self.activation_held = False
        f8 = bool(key_state(0x77) & 0x8000)
        activate = f8 and not self.f8_down
        self.f8_down = f8
        if key_state(27) & 0x8000:
            self.key(27)
        elif (self.mode in TYPING or self.using_head) and key_state(0x78) & 0x8000:
            self.pause()
        elif self.mode in ('Mouse', 'System', 'Select target', 'Calibrating', 'Eye setup', 'Choose action') and key_state(80) & 0x8000:
            self.pause()
        elif self.mode in ('Mouse', 'System', 'Calibrating', 'Eye setup', 'Choose action') and now - self.last_frame > MAX_GAP:
            self.pause('Tracking lost')
        elif self.mode == 'System' and windows_input.focus() != self.target:
            self.pause('Focus changed')
        elif self.mode == 'Select target' and activate:
            target = windows_input.focus()
            if target and self.ready_for_input():
                if now - self.last_frame <= MAX_GAP:
                    self.pause('System')
                    self.target = target
                    self.target_title = windows_input.target_name(target)

    def watch(self, done):
        # Keep checking even if a camera driver blocks during a read.
        while not done.wait(0.02):
            with self.lock:
                if self.stopped:
                    return
                self.check_safety(ctypes.windll.user32.GetAsyncKeyState, time.monotonic())
