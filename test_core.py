import unittest
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

from control import Controller, screen_point
from core import Pointer, Settings, map_axis, measure_hand, type_at


def hand(finger=None, x=.5, y=.5, gap=.2):
    gaps = [1.0] * 4
    if finger is not None:
        gaps[finger] = gap
    return x, y, gaps


class GestureTests(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual((map_axis(0), map_axis(1)), (0, 1))
        self.assertAlmostEqual(map_axis(.25, area=.5), 0)
        self.assertAlmostEqual(map_axis(.6, sensitivity=2), map_axis(.7))
        self.assertEqual(screen_point((0, 1), (1920, 1080)), (5, 1074))
        self.assertEqual(screen_point((1, 0), (1366, 768)), (1360, 5))

    def test_smoothing_and_jitter(self):
        pointer = Pointer()
        pointer.update(*hand(x=0), 0)
        pointer.update(*hand(x=1), .1)
        self.assertAlmostEqual(pointer.position[0], .35)
        pointer.update(*hand(x=.396), .2)
        self.assertAlmostEqual(pointer.position[0], .35)

    def test_normalized_gaps_both_hands(self):
        for scale in (.1, -.2):
            points = [SimpleNamespace(x=.5, y=.5) for _ in range(21)]
            points[17].x += scale
            points[8].y += scale * .4
            self.assertAlmostEqual(measure_hand(points, 800, 400)[2][0], .2)
            self.assertIsNone(measure_hand(points, 50, 25))

    def test_startup_closed_and_long_gap(self):
        pointer = Pointer()
        for i in range(6):
            self.assertIsNone(pointer.update(*hand(0), i / 5))
        pointer.update(*hand(), 1.1)
        pointer.update(*hand(), 1.3)
        pointer.update(*hand(0), 1.4)
        self.assertIsNone(pointer.update(*hand(), 2))
        self.assertFalse(pointer.ready)

    def test_dwell_rearm_and_timing(self):
        pointer = Pointer(Settings(dwell_seconds=.6))
        pointer.dwell = True
        actions = [pointer.update(*hand(), i / 5) for i in range(8)]
        self.assertEqual(actions, [None] * 4 + ['left'] + [None] * 3)
        for i in range(8, 12):
            self.assertIsNone(pointer.update(*hand(0), i / 5))
        for i in range(12, 18):
            self.assertIsNone(pointer.update(*hand(), i / 5))
        actions = [pointer.update(*hand(x=.8), i / 5) for i in range(18, 32)]
        self.assertEqual(actions.count('left'), 1)

    def test_typing(self):
        self.assertEqual(type_at('', (.06, .39)), 'Q')
        self.assertEqual(type_at('Q', (.1, .85)), 'Q ')
        self.assertEqual(type_at('Q', (.5, .85)), '')
        self.assertEqual(type_at('Q', (.8, .85)), 'Q\n')
        self.assertEqual(type_at('Q', (.8, .1)), 'Q')


class ControlTests(unittest.TestCase):
    def setUp(self):
        self.mouse = Mock()
        self.mouse.size.return_value = (1920, 1080)
        self.control = Controller(self.mouse, Settings())

    def activate(self):
        self.control.update(hand(), 0)
        self.control.update(hand(), .2)
        self.control.key(ord('m'))
        self.control.update(hand(), .3)
        self.control.update(hand(), .5)

    def drag(self):
        self.activate()
        for now in (.6, .9, 1.1, 1.2):
            self.control.update(hand(0, x=.8), now)
        self.mouse.mouseDown.assert_called_once_with()
        self.mouse.click.assert_not_called()
        self.assertGreater(self.mouse.moveTo.call_args.args[0], 960)

    def test_preview_and_activation_guard(self):
        self.control.key(ord('m'))
        for i, finger in enumerate([None, None, 0, None]):
            self.control.update(hand(finger), i * .2)
        self.assertEqual(self.control.mode, 'Preview')
        self.assertFalse(self.mouse.mock_calls)

    def test_left_click_freeze_hysteresis_and_debounce(self):
        self.activate()
        self.control.update(hand(0, x=.9), .6)
        self.control.update(hand(0, gap=.4), .75)
        self.mouse.click.assert_not_called()
        self.control.update(hand(x=.8), .8)
        self.assertEqual(self.mouse.moveTo.call_args, call(959, 539))
        self.control.update(hand(0), .85)
        self.control.update(hand(), 1)
        self.mouse.click.assert_called_once_with()

    def test_short_and_conflicting_pinches(self):
        self.activate()
        self.control.update(hand(0), .6)
        self.control.update(hand(), .65)
        self.control.update(hand(), .8)
        self.control.update((.5, .5, (.1, .1, 1, 1)), .9)
        self.control.update(hand(), 1.1)
        self.mouse.click.assert_not_called()
        self.mouse.rightClick.assert_not_called()

    def test_right_and_double(self):
        self.activate()
        for now, finger in ((.6, 1), (.8, None), (.9, None), (1.1, None),
                            (1.2, 2), (1.4, 2), (1.6, None)):
            self.control.update(hand(finger), now)
        self.mouse.rightClick.assert_called_once_with()
        self.mouse.doubleClick.assert_called_once_with()
        self.mouse.click.assert_not_called()

    def test_scroll(self):
        self.activate()
        for now, y in ((.6, .5), (.8, .49), (.9, .4), (1, .4), (1.1, .55)):
            self.control.update(hand(3, y=y), now)
        self.control.update(hand(), 1.2)
        self.assertEqual(self.mouse.scroll.call_args_list, [call(1), call(-1)])
        self.mouse.click.assert_not_called()

    def test_drop(self):
        self.drag()
        self.control.update(hand(), 1.3)
        self.control.pause()
        self.mouse.mouseUp.assert_called_once_with()
        self.mouse.click.assert_not_called()

    def test_loss_and_recovery(self):
        self.drag()
        self.control.update(None, 1.3)
        self.mouse.mouseUp.assert_called_once_with()
        self.mouse.reset_mock()
        for now in (1.4, 1.6, 1.8):
            self.control.update(hand(0), now)
        self.control.key(ord('m'))
        self.control.update(hand(), 2)
        self.assertFalse(self.mouse.mock_calls)

    def test_held_activation_key_cannot_resume(self):
        self.activate()
        self.control.update(None, .6)
        self.control.update(hand(), .7)
        self.control.update(hand(), .9)
        self.control.key(ord('m'))
        self.assertEqual(self.control.mode, 'Tracking lost')

    def test_pause_and_resume(self):
        self.drag()
        self.control.check_safety(lambda key: 0x8000 if key == 80 else 0, 1.3)
        self.mouse.mouseUp.assert_called_once_with()
        self.assertEqual(self.control.mode, 'Paused')
        self.activate()
        self.assertEqual(self.control.mode, 'Mouse')
        self.control.key(ord('d'))
        self.assertEqual(self.control.mode, 'Preview')

    def test_stalled_camera(self):
        self.drag()
        self.control.check_safety(lambda key: 0, 1.7)
        self.mouse.mouseUp.assert_called_once_with()
        self.assertEqual(self.control.mode, 'Tracking lost')

    def test_global_escape(self):
        self.drag()
        self.control.check_safety(lambda key: 0x8000 if key == 27 else 0, 1.3)
        self.assertTrue(self.control.stopped)
        self.mouse.mouseUp.assert_called_once_with()

    @patch('control.ctypes')
    def test_corner_during_shutdown(self, windows):
        self.drag()
        self.mouse.FailSafeException = RuntimeError
        self.mouse.mouseUp.side_effect = RuntimeError
        self.control.pause()
        windows.windll.user32.mouse_event.assert_called_once_with(4, 0, 0, 0, 0)
        self.assertTrue(self.control.stopped)


class CameraLoopTests(unittest.TestCase):
    def test_disconnect_during_drag(self):
        import main
        import numpy as np

        cv = main.cv2
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        with (
            patch.object(main, 'mouse') as mouse,
            patch.object(cv, 'VideoCapture'),
            patch.object(cv, 'imshow'),
            patch.object(cv, 'destroyAllWindows'),
            patch.object(cv, 'getWindowProperty', return_value=1),
            patch.object(cv, 'waitKey'),
            patch.object(main, 'read_hand') as read,
            patch.object(main, 'time') as clock,
            patch.object(main.Controller, 'watch'),
            patch.object(main.mp.solutions.hands, 'Hands'),
        ):
            mouse.FailSafeException = RuntimeError
            mouse.size.return_value = (1920, 1080)
            camera = Mock()
            cv.VideoCapture.return_value = camera
            camera.read.side_effect = [(True, frame)] * 7 + [(False, None)]
            cv.waitKey.side_effect = [-1, ord('m'), -1, -1, -1, -1, -1]
            clock.monotonic.side_effect = [0, .1, .3, .4, .6, .7, 1, 1.2]
            read.side_effect = [(hand(i), None) for i in [None] * 4 + [0] * 3]
            with self.assertRaisesRegex(SystemExit, 'Camera disconnected'):
                main.run(Settings())
            mouse.mouseDown.assert_called_once()
            mouse.mouseUp.assert_called_once()
            camera.release.assert_called_once()
            cv.destroyAllWindows.assert_called_once()


if __name__ == '__main__':
    unittest.main()
