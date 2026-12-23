"""Deterministic synthetic fixtures for Stage 2."""

import math
import unittest

from algorithms.hsv_histogram import hsv_histogram
from algorithms.lbp import lbp_histogram
from algorithms.phash import phash
from utils.image_utils import bgr_to_hsv, grayscale, resize


def pattern(width, height):
    return [[[(7*x + 3*y) % 240, (x*y) % 240, (x + 5*y) % 240]
             for x in range(width)] for y in range(height)]


class ImageTests(unittest.TestCase):
    def test_nearest_neighbor(self):
        image = [[[n] * 3 for n in row] for row in [[1, 2, 3], [4, 5, 6]]]
        result = resize(image, 2, 3)
        self.assertEqual(grayscale(result), [[1, 2], [1, 2], [4, 5]])
        result[0][0][0] = 0
        self.assertEqual(image[0][0][0], 1)
        self.assertEqual(result[1][0][0], 1)
        with self.assertRaises(ValueError):
            resize(image, 0, 1)

    def test_channel_order(self):
        self.assertEqual(grayscale([[[100, 0, 0], [0, 100, 0], [0, 0, 100]]]),
                         [[11.4, 58.7, 29.9]])
        self.assertEqual(bgr_to_hsv(0, 0, 0), (0, 0, 0))
        self.assertEqual(bgr_to_hsv(255, 255, 255), (0, 0, 1))
        self.assertEqual(bgr_to_hsv(255, 0, 255), (300, 1, 1))

    def test_invalid_images(self):
        for image in ([], [[]], [[[0]*3], []], [[[1, 2]]], [[[0, 0, 256]]],
                      [[[0, -1, 0]]], [[[1.0, 0, 0]]], [[[True, 0, 0]]]):
            for fn in (hsv_histogram, lbp_histogram, phash):
                with self.subTest(fn=fn.__name__, image=image), self.assertRaises(ValueError):
                    fn(image)


class HistogramTests(unittest.TestCase):
    def test_bins(self):
        hist = hsv_histogram([[[0, 0, 255], [0, 255, 0], [255, 0, 0], [0, 0, 0]]])
        self.assertEqual([i for i, n in enumerate(hist) if n], [0, 8, 26, 53])
        self.assertEqual(hist[8], 0.25)

    def test_normalization(self):
        image = pattern(37, 19)
        for fn, size in ((hsv_histogram, 72), (lbp_histogram, 256)):
            histogram = fn(image)
            self.assertEqual(len(histogram), size)
            self.assertAlmostEqual(sum(histogram), 1)
            self.assertGreaterEqual(min(histogram), 0)
            self.assertEqual(fn(image), histogram)

    def test_lbp_clockwise(self):
        for bit, index in enumerate((0, 1, 2, 5, 8, 7, 6, 3)):
            image = [[[0]*3 for _ in range(3)] for _ in range(3)]
            image[1][1] = [100]*3
            image[index // 3][index % 3] = [150]*3
            self.assertEqual(lbp_histogram(image)[1 << bit], 1)

    def test_lbp_equal_and_small(self):
        self.assertEqual(lbp_histogram([[[10]*3]*4]*4)[255], 1)
        for size in ((2, 3), (3, 2)):
            with self.assertRaisesRegex(ValueError, "3x3"):
                lbp_histogram(pattern(*size))


class HashTests(unittest.TestCase):
    def test_constant(self):
        self.assertEqual(phash([[[0]*3]]), "0"*64)
        self.assertEqual(phash([[[255]*3]]), "1" + "0"*63)

    def test_spatial_change(self):
        row = [[0, 0, 255]]*16 + [[255, 0, 0]]*16
        a, b = [row]*32, [row[::-1]]*32
        self.assertEqual(hsv_histogram(a), hsv_histogram(b))
        self.assertNotEqual(phash(a), phash(b))

    def test_brightness(self):
        image = pattern(61, 35)
        brighter = [[[c + 5 for c in pixel] for pixel in row] for row in image]
        result = phash(image)
        self.assertRegex(result, r"^[01]{64}$")
        self.assertEqual(result, phash(image))
        self.assertEqual(result, phash(brighter))

    def test_against_direct_2d_dct(self):
        gray = grayscale(pattern(32, 32))
        coefficients = []
        for v in range(8):
            for u in range(8):
                value = sum(gray[y][x] * math.cos((x + .5)*u*math.pi/32)
                            * math.cos((y + .5)*v*math.pi/32)
                            for y in range(32) for x in range(32))
                scale = 16 * math.sqrt((2 if u == 0 else 1) * (2 if v == 0 else 1))
                coefficients.append(value / scale)
        median = sorted(coefficients[1:])[31]
        expected = "".join("1" if c > median else "0" for c in coefficients)
        self.assertEqual(phash(pattern(32, 32)), expected)

    def test_describe_large_image_consistency(self):
        # Ảnh lớn hơn 64x64: thu nhỏ về 64x64 cho HSV và LBP, gọi phash trên ảnh gốc.
        for width, height in ((160, 120), (192, 128)):
            with self.subTest(width=width, height=height):
                image = pattern(width, height)
                small = resize(image, 64, 64)
                hsv = hsv_histogram(small)
                lbp = lbp_histogram(small)
                digest = phash(image)

                self.assertEqual(len(hsv), 72)
                self.assertAlmostEqual(sum(hsv), 1.0)
                self.assertGreaterEqual(min(hsv), 0.0)

                self.assertEqual(len(lbp), 256)
                self.assertAlmostEqual(sum(lbp), 1.0)
                self.assertGreaterEqual(min(lbp), 0.0)

                self.assertRegex(digest, r"^[01]{64}$")
                self.assertEqual(phash(small), digest)


if __name__ == "__main__":
    unittest.main()
