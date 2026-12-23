import unittest
from unittest.mock import patch

from algorithms import hamming
from algorithms.cosine import cosine_similarity, frame_distance
from algorithms.subsequence_dtw import subsequence_dtw


class CosineTests(unittest.TestCase):
    def test_parallel_and_opposite(self):
        self.assertAlmostEqual(cosine_similarity([3, 4], [6, 8]), 1)
        self.assertAlmostEqual(cosine_similarity([3, 4], [-6, -8]), -1)

    def test_orthogonal_and_partial(self):
        self.assertEqual(cosine_similarity([0, 1], [1, 0]), 0)
        self.assertAlmostEqual(cosine_similarity([3, 4], [1, 0]), 0.6)

    def test_zero(self):
        self.assertEqual(cosine_similarity([0, 0], [1, 1]), 0)
        self.assertEqual(cosine_similarity([1], [0]), 0)

    def test_invalid_vectors(self):
        for vector in ([], [float("nan")], [float("inf")]):
            with self.assertRaises(ValueError):
                cosine_similarity([1], vector)

    def test_extreme_scales(self):
        self.assertAlmostEqual(cosine_similarity([1e200, 0], [1e200, 0]), 1)
        self.assertAlmostEqual(cosine_similarity([1e-200], [1e-200]), 1)


class FrameTests(unittest.TestCase):
    def setUp(self):
        # Only Hamming is mocked. Fixtures use identical or complementary hashes.
        self.bits = self.enterContext(patch.object(
            hamming, "hamming_distance", create=True,
            side_effect=lambda a, b: 0 if a == b else 64))
        self.frame = {"hsv": [1, 0] + [0] * 70, "lbp": [1, 0] + [0] * 254,
                      "phash": "0" * 64}

    def test_weights(self):
        for key, weight in (("hsv", 0.4), ("lbp", 0.3), ("phash", 0.3)):
            with self.subTest(key=key):
                other = dict(self.frame)
                other[key] = "1" * 64 if key == "phash" else self.frame[key][::-1]
                self.assertAlmostEqual(frame_distance(self.frame, other), weight)

    def test_partial_hash(self):
        self.bits.side_effect = None
        self.bits.return_value = 32
        other = dict(self.frame, phash="01" * 32)
        self.assertAlmostEqual(frame_distance(self.frame, other), 0.15)
        self.bits.assert_called_once_with(self.frame["phash"], other["phash"])

    def test_invalid_hash(self):
        with self.assertRaises(ValueError):
            frame_distance(self.frame, dict(self.frame, phash="0"))

    def test_dtw_uses_histograms(self):
        a = self.frame
        b = dict(a, hsv=a["hsv"][::-1])
        result = subsequence_dtw([a, b], [b, a, b, a])
        self.assertEqual(result, {"cost": 0, "start_index": 1, "end_index": 2})
