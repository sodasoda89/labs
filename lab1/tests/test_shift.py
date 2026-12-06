from __future__ import annotations

import unittest

import numpy as np
from PIL import Image

from image_shift import _ring_coordinates, shift_by_rings


class RingShiftTests(unittest.TestCase):
    def test_ring_coordinates_are_unique(self):
        coords = _ring_coordinates(0, 0, 3, 3)
        self.assertEqual(len(coords), 12)
        self.assertEqual(len(set(coords)), 12)

    def test_outer_ring_rotation(self):
        # 3×3: внешний контур из 8 пикселей, центр не меняется.
        image = Image.new("RGB", (3, 3), (0, 0, 0))
        image.putpixel((0, 0), (255, 0, 0))
        result, rings = shift_by_rings(image, 1)
        self.assertEqual(result.getpixel((0, 0)), (0, 0, 0))
        self.assertEqual(result.getpixel((1, 0)), (255, 0, 0))
        self.assertEqual(rings[0]["perimeter"], 8)
        self.assertEqual(rings[0]["shift"], 1)

    def test_shift_is_modulo_perimeter(self):
        image = Image.new("RGB", (3, 3), (0, 0, 0))
        image.putpixel((0, 0), (255, 0, 0))
        result, rings = shift_by_rings(image, 9)  # 9 % 8 == 1
        self.assertEqual(result.getpixel((1, 0)), (255, 0, 0))
        self.assertEqual(rings[0]["shift"], 1)

    def test_zero_shift_keeps_image(self):
        image = Image.new("RGB", (4, 3), (10, 20, 30))
        result, _ = shift_by_rings(image, 0)
        self.assertTrue(np.array_equal(np.array(image), np.array(result)))

    def test_single_row(self):
        image = Image.new("RGB", (5, 1), (0, 0, 0))
        image.putpixel((0, 0), (255, 0, 0))
        result, rings = shift_by_rings(image, 1)
        self.assertEqual(result.getpixel((1, 0)), (255, 0, 0))
        self.assertEqual(rings[0]["perimeter"], 5)


if __name__ == "__main__":
    unittest.main()

