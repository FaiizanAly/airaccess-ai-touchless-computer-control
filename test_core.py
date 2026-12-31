import unittest

from core import Pointer, map_axis, type_at


class GestureTests(unittest.TestCase):
    def test_edges(self):
        self.assertEqual((map_axis(0), map_axis(1)), (0, 1))

    def test_smoothing(self):
        pointer = Pointer()
        pointer.update(0, 0, 1, 0)
        self.assertAlmostEqual(pointer.update(1, 1, 1, .1)[0][0], .35)

    def test_one_click_per_pinch(self):
        pointer = Pointer()
        gaps = [1, .2, .2, .2, .4, .6, .2, .2]
        clicks = [pointer.update(.5, .5, gap, i * .15)[1] for i, gap in enumerate(gaps)]
        self.assertEqual(clicks, [False, False, True, False, False, False, False, True])

    def test_tracking_loss(self):
        pointer = Pointer()
        pointer.update(.5, .5, 1, 0)
        pointer.update(.5, .5, .1, .1)
        self.assertFalse(pointer.update(.5, .5, .1, 1)[1])
        pointer.reset()
        self.assertIsNone(pointer.position)
        self.assertFalse(pointer.ready)

    def test_dwell(self):
        pointer = Pointer(dwell_seconds=1.2)
        clicks = [pointer.update(.5, .5, 1, i * .25)[1] for i in range(12)]
        self.assertEqual(sum(clicks), 1)

    def test_typing(self):
        self.assertEqual(type_at('', (.06, .39)), 'Q')
        self.assertEqual(type_at('Q', (.1, .85)), 'Q ')
        self.assertEqual(type_at('Q', (.5, .85)), '')
        self.assertEqual(type_at('Q', (.8, .85)), 'Q\n')
        self.assertEqual(type_at('Q', (.8, .1)), 'Q')


if __name__ == '__main__':
    unittest.main()
