"""Synthetic eye samples only. No real mouse or keyboard events."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from airclick import EYES, Blink, EyeCalibration, eye_sample
from airhead import Pose
from airtype import Keyboard
from control import Controller
from core import Settings, Pointer

OPEN = (.30, .25)
CLOSED = (.08, .06)


def landmarks():
    points = [SimpleNamespace(x=.5, y=.5) for _ in range(468)]
    for side, indices in enumerate(EYES):
        coords = [(0, 0), (10, -5), (30, -5), (40, 0), (30, 5), (10, 5)]
        for index, (x, y) in zip(indices, coords):
            points[index].x = (x + 120 + side * 100) / 640
            points[index].y = (y + 180) / 480
    return points


class EyeTests(unittest.TestCase):
    def setUp(self):
        self.eye = Blink(Settings(blink_min=.4, blink_max=1))
        self.eye.baseline = OPEN

    def feed(self, ticks, values):
        return [self.eye.update(values, i / 20) for i in ticks]

    def test_pixel_correct_ear(self):
        for value in eye_sample(landmarks(), 640, 480):
            self.assertAlmostEqual(value, .25)

    def test_invalid_eye_geometry(self):
        self.assertIsNone(eye_sample([], 640, 480))
        points = landmarks()
        points[33].x = points[133].x
        self.assertIsNone(eye_sample(points, 640, 480))
        points[33].x = float('nan')
        self.assertIsNone(eye_sample(points, 640, 480))

    def test_dark_eye_region(self):
        from main import read_eyes
        import numpy as np
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        self.assertIsNone(read_eyes(frame, SimpleNamespace(landmark=landmarks())))

    def test_missing_eye_is_not_closure(self):
        self.assertEqual(self.eye.update((None, .05), 0), 'unreliable')
        self.assertIsNone(self.eye.closed_since)

    def test_open_and_individual_eye_states(self):
        self.eye.update(OPEN, 0)
        self.assertEqual(self.eye.states, ('open', 'open'))
        self.eye.update((.08, .26), .05)
        self.assertEqual(self.eye.states, ('shut', 'open'))
        self.assertEqual(self.eye.update((.08, .26), .25), 'unreliable')

    def test_natural_blink(self):
        self.feed(range(6), OPEN)
        self.feed(range(6, 9), CLOSED)
        self.assertIn('natural', self.feed(range(9, 13), OPEN))

    def test_intentional_requires_reopening(self):
        self.feed(range(6), OPEN)
        self.assertFalse(any(self.feed(range(6, 16), CLOSED)))
        self.assertFalse(any(self.feed(range(16, 18), OPEN)))
        self.assertEqual(self.feed(range(18, 33), OPEN).count('intentional'), 1)

    def test_lower_boundary(self):
        self.feed(range(10), OPEN)
        self.feed(range(10, 18), CLOSED)
        self.assertIn('intentional', self.feed(range(18, 22), OPEN))

    def test_prolonged_is_cancelled(self):
        self.feed(range(10), OPEN)
        self.assertIn('prolonged', self.feed(range(10, 31), CLOSED))
        self.assertNotIn('intentional', self.feed(range(31, 42), OPEN))

    def test_missing_measurement_cannot_complete(self):
        self.feed(range(8), OPEN)
        self.feed(range(8, 18), CLOSED)
        self.assertEqual(self.eye.update(None, .9), 'unreliable')
        self.assertFalse(any(self.feed(range(19, 28), OPEN)))

    def test_reopening_interrupted(self):
        self.feed(range(6), OPEN)
        self.feed(range(6, 16), CLOSED)
        self.eye.update(OPEN, .8)
        self.eye.update(CLOSED, .85)
        self.assertNotIn('intentional', self.feed(range(18, 26), OPEN))

    def test_no_blink_during_cooldown(self):
        self.feed(range(7), OPEN)
        self.feed(range(7, 17), CLOSED)
        self.assertIn('intentional', self.feed(range(17, 23), OPEN))
        self.feed(range(23, 33), CLOSED)
        self.assertNotIn('intentional', self.feed(range(33, 40), OPEN))

    def test_no_stalled_blink(self):
        self.feed(range(9), OPEN)
        self.eye.update(CLOSED, .45)
        self.assertEqual(self.eye.update(OPEN, 1), 'unreliable')

    def test_calibration_medians_and_timing(self):
        calibration = EyeCalibration(Settings())
        closed = [range(55, 58), range(70, 74), range(90, 104), range(126, 141)]
        for tick in range(150):
            pair = CLOSED if any(tick in span for span in closed) else OPEN
            if calibration.collect(pair, tick / 20):
                break
        self.assertEqual(calibration.detector.baseline, OPEN)
        self.assertEqual(len(calibration.deliberate), 2)
        self.assertGreater(calibration.detector.minimum, .38)

    def test_calibration_rejects_overlapping_long_natural_blink(self):
        setup = EyeCalibration(Settings())
        closed = [range(55, 66), range(90, 93), range(105, 117), range(140, 153)]
        with self.assertRaisesRegex(ValueError, 'overlap'):
            for tick in range(165):
                pair = CLOSED if any(tick in span for span in closed) else OPEN
                setup.collect(pair, tick / 20)

    def test_invalid_and_insufficient_samples(self):
        setup = EyeCalibration(Settings())
        self.assertFalse(setup.collect(OPEN, 0))
        with self.assertRaises(ValueError):
            setup.collect(OPEN, 61)
        with self.assertRaises(ValueError):
            EyeCalibration(Settings()).collect((0, .2), .5)

    def test_unstable_open_samples(self):
        setup = EyeCalibration(Settings())
        with self.assertRaises(ValueError):
            for i in range(60):
                setup.collect(OPEN if i % 2 else CLOSED, i / 20)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.win = self.enterContext(patch('control.windows_input'))
        self.win.focus.return_value = (10, 11, 12)
        self.mouse = Mock()
        self.mouse.size.return_value = (1366, 768)
        self.c = Controller(self.mouse, Settings(smoothing=1, dead_zone=0))
        self.c.key(ord('h'))
        self.c.head.profile = [(0, 0), (-10, 0), (10, 0), (0, -10), (0, 10)]
        self.c.head.eyes.baseline = OPEN
        self.c.key(ord('b'))
        self.tick = 0

    def feed(self, pair=OPEN, count=10, x=0, y=0):
        for _ in range(count):
            self.c.update_head(Pose(x, y, (.5, .5), .3), self.tick / 20, eyes=pair)
            self.tick += 1

    def activate(self, choice='1'):
        self.c.key(ord('r'))
        self.c.key(ord(choice))
        self.feed()
        self.c.key(ord('m'))
        self.feed()
        self.assertEqual(self.c.mode, 'Mouse')

    def test_menu_and_left_once(self):
        self.activate()
        self.feed(CLOSED)
        self.mouse.click.assert_not_called()
        self.feed(OPEN, 30)
        self.mouse.click.assert_called_once()
        self.assertEqual(self.c.head.action, 'left')

    def test_right_one_shot(self):
        self.activate('2')
        self.feed(CLOSED)
        self.feed(OPEN, 20)
        self.mouse.rightClick.assert_called_once()
        self.feed(CLOSED)
        self.feed()
        self.mouse.click.assert_called_once()

    def test_double_no_left(self):
        self.activate('3')
        self.feed(CLOSED)
        self.feed()
        self.mouse.doubleClick.assert_called_once()
        self.mouse.click.assert_not_called()

    def test_head_action_menu(self):
        self.c.key(ord('r'))
        self.feed()
        self.feed(OPEN, 32, 7)
        self.assertEqual(self.c.head.action, 'double')
        self.assertEqual(self.c.mode, 'Preview')
        self.assertFalse(self.mouse.mock_calls)

    def test_hold_stable_point(self):
        self.activate()
        start = self.c.head.position
        self.feed(CLOSED, 10, .4)
        self.assertEqual(self.c.head.position, start)
        self.feed(OPEN, 3, .4)
        self.mouse.click.assert_called_once()
        self.assertEqual(self.c.head.position, start)

    def test_motion_cancels(self):
        self.activate()
        self.feed(CLOSED, 10, 5)
        self.feed()
        self.mouse.click.assert_not_called()

    def test_eye_loss_does_not_resume(self):
        self.activate()
        self.feed(CLOSED)
        self.feed(None, 1)
        self.feed()
        self.assertEqual(self.c.mode, 'Eyes unreliable')
        self.mouse.click.assert_not_called()

    def test_multiple_faces_cancel(self):
        self.activate()
        self.feed(CLOSED)
        self.c.update_head(None, 1.5, 'Multiple faces')
        self.feed()
        self.assertEqual(self.c.mode, 'Multiple faces')
        self.mouse.click.assert_not_called()

    def test_practice_blink(self):
        self.c.key(ord('t'))
        self.feed(OPEN, 40, -9, -2)
        self.assertEqual(self.c.keyboard.text, '')
        self.feed(CLOSED, 10, -9, -2)
        self.feed(OPEN, 8, -9, -2)
        self.assertEqual(self.c.keyboard.text, 'q')
        self.assertFalse(self.mouse.mock_calls)

    def test_key_change_cancels_even_small_move(self):
        self.c.key(ord('t'))
        self.feed(OPEN, 12, -8.25, -2)
        self.feed(CLOSED, 10, -7.7, -2)
        self.feed(OPEN, 6, -8.25, -2)
        self.assertEqual(self.c.keyboard.text, '')

    def test_protected_blink_typing(self):
        self.c.key(ord('t'))
        self.c.key(ord('s'))
        self.feed()
        self.c.check_safety(lambda k: 0x8000 if k == 0x77 else 0, .46)
        self.feed(OPEN, 12, -9, -2)
        self.feed(CLOSED, 10, -9, -2)
        self.feed(OPEN, 10, -9, -2)
        self.win.send_key.assert_called_once_with((10, 11, 12), 'q')
        self.feed(CLOSED, 10, -9, -2)
        self.win.focus.return_value = None
        self.feed()
        self.assertIsNone(self.c.target)
        self.assertEqual(self.win.send_key.call_count, 1)
        self.mouse.click.assert_not_called()

    def test_setup_cannot_activate(self):
        self.c.key(ord('e'))
        self.feed()
        self.c.key(ord('m'))
        self.assertEqual(self.c.mode, 'Eye setup')
        self.feed(None, 1)
        self.assertIsNone(self.c.head.eyes.baseline)
        self.assertFalse(self.mouse.mock_calls)

    def test_optional_pause_does_not_click(self):
        self.c = Controller(self.mouse, Settings(pause_closed=True))
        self.c.key(ord('h'))
        self.c.head.profile = [(0, 0), (-10, 0), (10, 0), (0, -10), (0, 10)]
        self.c.head.eyes.baseline = OPEN
        self.c.key(ord('b'))
        self.activate()
        self.feed(CLOSED, 28)
        self.feed()
        self.assertEqual(self.c.mode, 'Closed - paused')
        self.mouse.click.assert_not_called()

    def test_cannot_activate_with_closed_eyes(self):
        self.feed()
        self.feed(CLOSED, 4)
        self.c.key(ord('m'))
        self.assertEqual(self.c.mode, 'Preview')

    def test_setup_to_blink_preview(self):
        self.c.key(ord('e'))
        self.feed(OPEN, 55)
        for frames in (3, 4, 13, 14):
            self.feed(CLOSED, frames)
            self.feed(OPEN, 20)
        self.assertEqual(self.c.mode, 'Eyes ready')
        self.c.key(ord('b'))
        self.feed()
        self.feed(CLOSED, 14)
        self.feed(OPEN, 4)
        self.assertEqual(self.c.head.eyes.status, 'Intentional')
        self.assertFalse(self.mouse.mock_calls)
        self.win.send_key.assert_not_called()

    def test_shutdown_during_closure(self):
        self.activate()
        self.feed(CLOSED)
        self.c.key(27)
        self.feed()
        self.assertIsNone(self.c.head.eyes.closed_since)
        self.assertIsNone(self.c.head.locked)
        self.mouse.click.assert_not_called()
        self.win.send_key.assert_not_called()

    def test_switch_and_stop(self):
        self.activate()
        self.feed(CLOSED)
        self.c.key(ord('a'))
        self.assertTrue(self.c.head.adaptive)
        self.assertFalse(self.c.head.blink)
        self.assertEqual(self.c.mode, 'Preview')
        self.c.key(ord('d'))
        self.assertFalse(self.c.head.adaptive)
        self.c.check_safety(lambda k: 0x8000 if k == 0x78 else 0, 1.5)
        self.assertEqual(self.c.mode, 'Paused')
        self.c.check_safety(lambda k: 0x8000 if k == 27 else 0, 1.6)
        self.assertTrue(self.c.stopped)
        self.mouse.click.assert_not_called()


class DwellTests(unittest.TestCase):
    def test_fixed_and_bounded_adaptive(self):
        for adaptive in (False, True):
            pointer = Pointer(Settings(dwell_seconds=1, adaptive_extra=.5))
            pointer.adaptive = adaptive
            pointer.position = (.2, .2)
            pointer.dwell_click(0)
            pointer.position = (.22, .2)
            action = pointer.dwell_click(1)
            self.assertEqual(action, None if adaptive else 'left')
            if adaptive:
                self.assertLessEqual(pointer.delay, 1.5)
                self.assertEqual(pointer.dwell_click(1.5), 'left')
            self.assertIsNone(pointer.dwell_click(3))

    def test_keyboard_drift_resets_timer(self):
        board = Keyboard(Settings(dwell_seconds=1))
        board.select((.03, .4), None, 0, True, True, True)
        board.select((.07, .4), None, .9, True, True, True)
        self.assertEqual(board.progress, 0)
        self.assertEqual(board.select((.07, .4), None, 2, True, True, True), 'Q')

