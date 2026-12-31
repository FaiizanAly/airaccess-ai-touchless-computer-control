"""Control modes and Windows input, independent of the preview."""
import ctypes
import time
from threading import Lock

from airtype import Keyboard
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
        self.pointer = Pointer(settings)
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
        self.mode = reason
        self.pointer.reset()
        self.keyboard.reset()
        self.target = None
        self.target_title = ''
        self.release()

    def key(self, key):
        if key == 27:
            self.stopped = True
            self.pause()
        elif key == ord('p'):
            self.pause()
        elif key == ord('t'):
            self.pause('Practice')
        elif key == ord('s') and self.mode == 'Practice':
            self.pause('Select target')
        elif key == ord('d'):
            self.pause('Practice' if self.mode in TYPING else 'Preview')
            self.pointer.dwell = not self.pointer.dwell
        elif key == ord('m') and not self.activation_held:
            # Ignore keyboard repeat if tracking is lost while M stays down.
            self.activation_held = True
            if self.mode != 'Mouse' and self.pointer.ready and self.pointer.open_since is not None:
                self.size = self.mouse.size()
                self.pause('Mouse')

    def update(self, hand, now):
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

    def type_key(self, action, now):
        pointer = self.pointer
        board = self.keyboard
        key = board.select(pointer.position, action, now, pointer.dwell,
                           pointer.ready and pointer.open_since is not None)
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
        elif self.mode in TYPING and key_state(0x78) & 0x8000:
            self.pause()
        elif self.mode in ('Mouse', 'System', 'Select target') and key_state(80) & 0x8000:
            self.pause()
        elif self.mode in ('Mouse', 'System') and now - self.last_frame > MAX_GAP:
            self.pause('Tracking lost')
        elif self.mode == 'System' and windows_input.focus() != self.target:
            self.pause('Focus changed')
        elif self.mode == 'Select target' and activate:
            target = windows_input.focus()
            if target and self.pointer.ready and self.pointer.open_since is not None:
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
