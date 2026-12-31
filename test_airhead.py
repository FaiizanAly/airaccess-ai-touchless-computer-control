import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from airhead import Calibration, HeadPointer, Pose, estimate, face_sample, map_angle
from control import Controller
from core import Settings

PROFILE = [(0, 0), (-10, 0), (10, 0), (0, -10), (0, 10)]


def pose(x=0, y=0):
    return Pose(x, y, (.5, .5), .3)


def mesh():
    points = [SimpleNamespace(x=.5, y=.5, z=0.) for _ in range(468)]
    points[234].x, points[454].x = .35, .65
    points[10].y, points[152].y = .3, .7
    return points


class LandmarkTests(unittest.TestCase):
    def test_relative_depth_and_translation(self):
        points = mesh()
        points[454].z = points[152].z = .05
        first = estimate(points, 640, 480)
        self.assertGreater(first.yaw, 0)
        self.assertAlmostEqual(first.yaw, first.pitch)
        for point in points:
            point.x += .1
            point.y -= .1
            point.z += .2
        shifted = estimate(points, 1280, 960)
        self.assertAlmostEqual(first.yaw, shifted.yaw)
        self.assertAlmostEqual(first.pitch, shifted.pitch)

    def test_mirrored_horizontal_and_up(self):
        points = mesh()
        points[454].z = points[10].z = .05
        for point in points:
            point.x = 1 - point.x
        angles = estimate(points, 640, 480)
        self.assertLess(angles.yaw, 0)
        self.assertLess(angles.pitch, 0)

    def test_invalid_landmarks(self):
        self.assertIsNone(estimate([], 640, 480))
        self.assertIsNone(estimate(mesh(), 100, 80))
        for invalid in (float('nan'), float('inf')):
            points = mesh()
            points[152].z = invalid
            self.assertIsNone(estimate(points, 640, 480))

    def test_count_and_ambiguous_input(self):
        face = SimpleNamespace(landmark=mesh())
        self.assertEqual(face_sample([], 640, 480), (None, 'No face'))
        self.assertEqual(face_sample([face, face], 640, 480), (None, 'Multiple faces'))
        self.assertIsNotNone(face_sample([face], 640, 480)[0])

    def test_axis_limits_dead_zone_and_sensitivity(self):
        self.assertEqual(map_angle(2, 1, -8, 12, 2, 1), .5)
        self.assertEqual(map_angle(7, 1, -8, 12, 1, 1), .75)
        self.assertEqual(map_angle(7, 1, -8, 12, 2, 1), 1)
        self.assertEqual(map_angle(-25, 1, -8, 12, 2, 1), 0)

    def test_calibration_median_and_asymmetric_range(self):
        calibration = Calibration()
        for i, (x, y) in enumerate([(2, 3), (-7, 3), (13, 3), (2, -5), (2, 15)]):
            calibration.collect(pose(), i * 4, 1)
            for j in range(12):
                calibration.collect(pose(x + (j == 0), y), i * 4 + 2 + j*.04, 1)
        self.assertEqual(calibration.poses[0], (2, 3))
        self.assertEqual(calibration.poses[-1], (2, 15))

    def test_reject_noisy_or_reversed_range(self):
        for unstable in (True, False):
            calibration = Calibration()
            calibration.poses = [(0, 0)]
            calibration.collect(pose(), 0, 1)
            with self.assertRaises(ValueError):
                for j in range(80):
                    x = -10 * (j % 2) if unstable else 4
                    calibration.collect(pose(x), 2 + j * .1, 1)

    def test_independent_axes_and_filter(self):
        head = HeadPointer(Settings(head_x=2, head_y=1, smoothing=.5, dead_zone=0))
        head.profile = PROFILE
        head.track(pose(), 0)
        head.track(pose(5, -5), .1)
        self.assertEqual(head.position, (.75, .375))
        self.assertEqual(head.direction, 'Right Up')


class HeadControlTests(unittest.TestCase):
    def setUp(self):
        self.mouse = Mock()
        self.mouse.size.return_value = (1366, 768)
        self.c = Controller(self.mouse, Settings(smoothing=1, dwell_seconds=.5, dead_zone=0))
        self.c.key(ord('h'))
        self.c.head.profile = PROFILE

    def activate(self):
        self.c.update_head(pose(), 0)
        self.c.update_head(pose(), .31)
        self.c.key(ord('m'))
        self.assertEqual(self.c.mode, 'Mouse')

    def test_no_activation_without_calibration(self):
        self.c.head.profile = None
        self.c.update_head(pose(), 0)
        self.c.update_head(pose(), .31)
        self.c.key(ord('m'))
        self.c.key(ord('t'))
        self.assertFalse(self.mouse.mock_calls)
        self.assertNotIn(self.c.mode, ('Practice', 'Mouse'))

    def test_calibration_safe_until_explicit_activation(self):
        self.c.key(ord('c'))
        for i, (x, y) in enumerate(PROFILE):
            for j in range(33):
                self.c.update_head(pose(x, y), (33*i+j) / 10)
        self.assertEqual(self.c.head.profile, PROFILE)
        self.assertEqual(self.c.mode, 'Preview')
        self.assertFalse(self.mouse.mock_calls)

    def test_quick_neutral_is_preview_only(self):
        self.c.key(ord('n'))
        for j in range(33):
            self.c.update_head(pose(2, -3), j / 10)
        self.assertEqual(self.c.head.profile[0], (2, -3))
        self.assertEqual(self.c.head.profile[2], (14, -3))
        self.assertEqual(self.c.head.position, (.5, .5))
        self.assertEqual(self.c.mode, 'Preview')
        self.assertFalse(self.mouse.mock_calls)

    def test_interrupted_calibration(self):
        self.c.key(ord('c'))
        self.c.update_head(pose(), 0)
        self.c.update_head(None, .1)
        self.assertIsNone(self.c.head.calibration)
        self.assertIsNone(self.c.head.profile)
        self.assertFalse(self.mouse.mock_calls)

    def test_dwell_startup_cooldown_and_rearm(self):
        self.c.key(ord('d'))
        self.activate()
        for j in range(4, 17):
            self.c.update_head(pose(), j / 10)
        self.mouse.click.assert_not_called()
        for j in range(17, 35):
            self.c.update_head(pose(5), j / 10)
        self.mouse.click.assert_called_once()
        for j in range(35, 43):
            self.c.update_head(pose(5, 5), j / 10)
        self.assertEqual(self.mouse.click.call_count, 2)

    def test_dwell_tolerance_resets_progress(self):
        head = HeadPointer(Settings(dwell_radius=.01, dwell_seconds=.5))
        head.ready = head.armed = True
        head.position = (.1, .1)
        head.click(0)
        head.position = (.12, .1)
        head.click(.4)
        self.assertIsNone(head.click(.6))
        self.assertEqual(head.click(1), 'left')
        head.position = (.4, .3)
        head.armed = True
        self.assertIsNone(head.click(1.4))
        self.assertIsNone(head.anchor)

    def test_boundary_output_and_no_hand_conflict(self):
        self.activate()
        self.c.update_head(pose(), .4)
        self.c.update_head(pose(-11, 11), .72)
        self.mouse.moveTo.assert_called_once_with(5, 762)
        self.c.update((.7, .7, (1, 1, 1, 1)), .8)
        self.mouse.moveTo.assert_called_once()
        self.mouse.click.assert_not_called()

    def test_multiple_faces_require_new_activation(self):
        self.activate()
        self.c.update_head(None, .4, 'Multiple faces')
        self.assertEqual(self.c.mode, 'Multiple faces')
        self.c.update_head(pose(), .5)
        self.c.update_head(pose(), .85)
        self.mouse.moveTo.assert_not_called()
        self.c.check_safety(lambda k: 0, .86)
        self.c.key(ord('m'))
        self.assertEqual(self.c.mode, 'Mouse')

    def test_discontinuous_face_pauses(self):
        self.activate()
        self.c.update_head(Pose(0, 0, (.85, .5), .3), .4)
        self.assertEqual(self.c.mode, 'Face changed')
        self.mouse.moveTo.assert_not_called()

    def test_global_pause_and_stop(self):
        self.activate()
        self.c.check_safety(lambda k: 0x8000 if k == 0x78 else 0, .4)
        self.assertEqual(self.c.mode, 'Paused')
        self.c.check_safety(lambda k: 0x8000 if k == 27 else 0, .5)
        self.assertTrue(self.c.stopped)

    def test_head_switch_releases_drag(self):
        self.c.key(ord('h'))
        self.c.held = True
        self.c.key(ord('h'))
        self.mouse.mouseUp.assert_called_once()
        self.assertFalse(self.c.head.dwell)
        self.assertEqual(self.c.mode, 'Preview')

    def type_q(self):
        self.c.update_head(pose(), .4)
        for i in range(5, 19):
            self.c.update_head(pose(-9, -2), i / 10)

    def test_head_practice_dwell(self):
        self.c.key(ord('t'))
        self.type_q()
        self.assertEqual(self.c.keyboard.selected, 'Q')
        self.assertEqual(self.c.keyboard.text, 'q')
        self.assertFalse(self.mouse.mock_calls)

    @patch('control.windows_input')
    def test_protected_typing_and_focus_loss(self, windows):
        windows.focus.return_value = (1, 2, 3)
        self.c.key(ord('t'))
        self.c.key(ord('s'))
        self.c.update_head(pose(), 0)
        self.c.update_head(pose(), .31)
        self.c.check_safety(lambda k: 0x8000 if k == 0x77 else 0, .32)
        self.type_q()
        windows.send_key.assert_called_once_with((1, 2, 3), 'q')
        self.mouse.moveTo.assert_not_called()
        self.mouse.click.assert_not_called()
        windows.focus.return_value = None
        self.c.update_head(pose(), 1.9)
        self.assertIsNone(self.c.target)
        self.assertEqual(self.c.mode, 'Focus changed')

    def test_detector_switch_and_cleanup(self):
        import main
        import numpy as np
        cv = main.cv2
        with (
            patch.object(main, 'mouse'),
            patch.object(main.Controller, 'watch'),
            patch.object(cv, 'VideoCapture') as camera,
            patch.object(cv, 'imshow'),
            patch.object(cv, 'destroyAllWindows') as close,
            patch.object(cv, 'getWindowProperty', return_value=1),
            patch.object(cv, 'waitKey', side_effect=[ord('h'), 27]),
            patch.object(main.mp.solutions.hands, 'Hands') as hands,
            patch.object(main.mp.solutions.face_mesh, 'FaceMesh') as mesh_model,
            patch.object(main, 'read_hand', return_value=(None, None)) as hand,
            patch.object(main, 'read_face', return_value=(None, 'No face', None)) as face,
        ):
            camera.return_value.read.return_value = True, np.zeros((480, 640, 3), dtype=np.uint8)
            main.run(Settings())
            hand.assert_called_once()
            face.assert_called_once()
            hands.return_value.__exit__.assert_called_once()
            mesh_model.return_value.__exit__.assert_called_once()
            camera.assert_called_once()
            camera.return_value.release.assert_called_once()
            close.assert_called_once()

