import unittest
from unittest.mock import Mock, patch

from airtype import Keyboard, key_at, keys
from control import Controller
from core import Settings
import windows_input


def point(label):
    for key, x, y, right, bottom in keys():
        if key == label:
            return (x + right) / 2, (y + bottom) / 2
    raise ValueError(label)


def sample(key='Q', pinch=False):
    x, y = point(key)
    return x, y, (0.2 if pinch else 1, 1, 1, 1)


class KeyboardTests(unittest.TestCase):
    def setUp(self):
        self.board = Keyboard(Settings(dwell_seconds=.6))

    def test_layout_and_edges(self):
        labels = [k for k, *_ in keys()]
        self.assertEqual(len(labels), len(set(labels)))
        self.assertTrue(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') <= set(labels))
        for gap in (0, .008, .025):
            for key, x, y, r, b in keys(gap):
                self.assertEqual(key_at((x, y), gap), key)
                self.assertEqual(key_at(((x+r)/2, (y+b)/2), gap), key)
                self.assertNotEqual(key_at((r, b), gap), key)
        self.assertIsNone(key_at((0, 0)))
        self.assertIsNone(key_at(None))

    def test_shift_caps_and_symbols(self):
        for key in ['A', 'Shift', 'B', 'C', 'Caps', 'D', 'Shift', 'E',
                    '2', 'Shift', '2', 'Shift', '/', 'Shift', '\\']:
            self.board.press(key)
        self.assertEqual(self.board.text, 'aBcDe2@?|')
        self.assertTrue(self.board.caps)
        self.assertFalse(self.board.shift)

    def test_practice_editing(self):
        for key in ['A', 'B', 'C', 'Left', 'Delete', 'Backspace',
                    'Left', 'Right', 'Space', 'Tab', 'Enter']:
            self.board.press(key)
        self.assertEqual(self.board.text, 'a \t\n')
        self.board.press('Clear')
        self.assertEqual((self.board.text, self.board.cursor), ('', 0))

    def test_clear_never_sent(self):
        send = Mock()
        self.assertFalse(self.board.press('Clear', send))
        send.assert_not_called()

    def test_dwell_changes_key_and_ignores_gap(self):
        select = self.board.select
        self.assertIsNone(select(point('A'), None, 0, True))
        self.assertIsNone(select(point('B'), None, .55, True))
        self.assertIsNone(select(point('B'), None, .8, True))
        self.assertEqual(select(point('B'), None, 1.2, True), 'B')
        select(None, None, 1.3, True)
        self.assertIsNone(select(point('B'), None, 2, True))
        self.assertIsNone(select(point('B'), None, 3, True))

    def test_render_all_modes(self):
        import numpy as np
        from main import draw
        camera = np.zeros((480, 640, 3), dtype=np.uint8)
        pointer = Controller(Mock(), Settings()).pointer
        self.board.selected = 'Q'
        self.board.progress = .5
        for mode in ('Practice', 'Select target', 'System'):
            image = draw(camera, None, mode, pointer, self.board, 'Test', 30, 1)
            self.assertEqual(image.shape, (522, 900, 3))
            self.assertEqual(tuple(image[190, 25]), (70, 225, 255))


class TypingTests(unittest.TestCase):
    def setUp(self):
        self.windows = self.enterContext(patch('control.windows_input'))
        self.windows.focus.return_value = (1, 2, 3)
        self.windows.send_key.return_value = True
        self.mouse = Mock()
        self.c = Controller(self.mouse, Settings(area=1, smoothing=1, dwell_seconds=.5))
        self.c.key(ord('t'))

    def activate(self):
        self.c.key(ord('s'))
        self.c.update(sample(), 0)
        self.c.update(sample(), .2)
        self.c.check_safety(lambda k: 0x8000 if k == 0x77 else 0, .21)
        self.assertEqual(self.c.mode, 'System')

    def pinch(self, key='Q'):
        for t, closed in ((.3, False), (.5, False), (.6, True), (.8, False)):
            self.c.update(sample(key, closed), t)

    def test_practice_pinch_only(self):
        self.pinch()
        self.c.update(sample('Q', True), .85)
        self.c.update(sample(), 1)
        self.assertEqual(self.c.keyboard.text, 'q')
        self.assertFalse(self.mouse.mock_calls)
        self.windows.send_key.assert_not_called()

    def test_dwell_once_per_key(self):
        self.c.key(ord('d'))
        for i in range(18):
            self.c.update(sample('W' if i < 10 else 'E'), i * .15)
        self.assertEqual(self.c.keyboard.text, 'we')

    def test_hold_locks_letter_without_drag(self):
        self.c.update(sample(), 0)
        self.c.update(sample(), .2)
        for i in range(3, 18):
            self.c.update(sample('E', True), i / 10)
        self.c.update(sample(), 1.9)
        self.assertEqual(self.c.keyboard.text, 'q')
        self.assertFalse(self.mouse.mock_calls)

    def test_repeat_backspace(self):
        self.c.keyboard.text = 'abcdef'
        self.c.keyboard.cursor = 6
        for i in range(18):
            self.c.update(sample('Backspace', i >= 3), i / 10)
        self.c.update(sample(), 1.8)
        self.assertEqual(self.c.keyboard.text, 'ab')

    def test_need_arm_tracking_and_external_window(self):
        f8 = lambda k: 0x8000 if k == 0x77 else 0
        self.c.check_safety(f8, 0)
        self.assertEqual(self.c.mode, 'Practice')
        self.c.key(ord('s'))
        self.c.check_safety(lambda k: 0, .1)
        self.c.check_safety(f8, .2)
        self.assertEqual(self.c.mode, 'Select target')
        self.windows.focus.return_value = None
        self.c.update(sample(), .3)
        self.c.update(sample(), .5)
        self.c.check_safety(lambda k: 0, .51)
        self.c.check_safety(f8, .52)
        self.assertIsNone(self.c.target)

    def test_system_no_mouse_or_practice_text(self):
        self.activate()
        self.pinch()
        self.windows.send_key.assert_called_once_with((1, 2, 3), 'q')
        self.assertEqual(self.c.keyboard.text, '')
        self.mouse.moveTo.assert_not_called()
        self.mouse.click.assert_not_called()

    def test_focus_change_cancels_pending_selection(self):
        self.activate()
        self.c.update(sample(), .3)
        self.c.update(sample(), .5)
        self.c.update(sample('Q', True), .6)
        self.windows.focus.return_value = (1, 9, 3)
        self.c.update(sample(), .8)
        self.assertEqual(self.c.mode, 'Focus changed')
        self.windows.send_key.assert_not_called()

    def test_target_disappears(self):
        self.activate()
        self.windows.focus.return_value = None
        self.c.check_safety(lambda k: 0, .3)
        self.assertIsNone(self.c.target)

    def test_loss_and_no_auto_resume(self):
        self.activate()
        self.c.keyboard.press('Shift')
        self.c.update(None, .3)
        self.assertFalse(self.c.keyboard.shift)
        self.pinch()
        self.assertEqual(self.c.mode, 'Tracking lost')
        self.windows.send_key.assert_not_called()

    def test_pause_and_escape(self):
        self.activate()
        self.c.keyboard.press('Caps')
        self.c.check_safety(lambda k: 0x8000 if k == 0x78 else 0, .3)
        self.assertFalse(self.c.keyboard.caps)
        self.assertIsNone(self.c.target)
        self.c.check_safety(lambda k: 0x8000 if k == 27 else 0, .4)
        self.assertTrue(self.c.stopped)

    def test_switch_releases_drag_and_modifiers(self):
        self.c.mode = 'Mouse'
        self.c.held = True
        self.c.key(ord('t'))
        self.mouse.mouseUp.assert_called_once()
        self.activate()
        self.c.keyboard.press('Shift')
        self.c.key(ord('t'))
        self.assertFalse(self.c.keyboard.shift)
        self.assertIsNone(self.c.target)

    def test_failed_send_disarms(self):
        self.activate()
        self.windows.send_key.return_value = False
        self.pinch()
        self.assertEqual(self.c.mode, 'Input blocked')


class WindowsTests(unittest.TestCase):
    def setUp(self):
        self.user = self.enterContext(patch('windows_input.user'))
        self.user.GetAsyncKeyState.return_value = 0
        self.focus = self.enterContext(patch('windows_input.focus', return_value=(1, 2, 3)))

    def test_last_focus_check_and_modifiers(self):
        self.assertFalse(windows_input.send_key((1, 9, 3), 'a'))
        self.user.GetAsyncKeyState.return_value = 0x8000
        self.assertFalse(windows_input.send_key((1, 2, 3), 'a'))
        self.user.SendInput.assert_not_called()

    def test_paired_unicode_and_extended_keys(self):
        self.user.SendInput.return_value = 2
        for value, vk, scan, flags in [('A', 0, 65, 4), ('Left', 37, 0, 1), ('Tab', 9, 0, 0)]:
            self.assertTrue(windows_input.send_key((1, 2, 3), value))
            events = self.user.SendInput.call_args.args[1]
            down, up = [e.data.key for e in events]
            self.assertEqual((down.vk, down.scan, down.flags), (vk, scan, flags))
            self.assertEqual(up.flags, flags | 2)

    def test_partial_send_retries_release_only(self):
        self.user.SendInput.return_value = 1
        self.assertFalse(windows_input.send_key((1, 2, 3), 'Enter'))
        self.assertEqual(self.user.SendInput.call_count, 2)
        self.assertEqual(self.user.SendInput.call_args.args[0], 1)


class WindowGuardTests(unittest.TestCase):
    @patch('windows_input.user')
    @patch('windows_input.process_id')
    def test_pin_uses_pointer_sized_handle_without_activation(self, pid, user):
        import os
        import ctypes
        user.FindWindowW.return_value = 21
        pid.return_value = os.getpid()
        for pinned, handle in [(True, -1), (False, -2)]:
            windows_input.pin_preview('Test', pinned)
            args = user.SetWindowPos.call_args.args
            self.assertEqual(args[1].value, ctypes.c_void_p(handle).value)
            self.assertTrue(args[-1] & 0x10)

    @patch('windows_input.user')
    @patch('windows_input.process_id')
    def test_focus_rejects_own_window_and_menu(self, pid, user):
        import os
        def populate(thread, info):
            info._obj.active = 15
            info._obj.focus = 16
            info._obj.flags = flags
            return True

        flags = 0
        user.GetGUIThreadInfo.side_effect = populate
        user.GetForegroundWindow.return_value = 15
        pid.return_value = os.getpid()
        self.assertIsNone(windows_input.focus())
        pid.return_value += 1
        self.assertEqual(windows_input.focus(), (15, 16, pid.return_value))
        flags = 4
        self.assertIsNone(windows_input.focus())
