"""Kiểm thử đơn vị cho algorithms/hamming.py."""

import unittest

from algorithms.hamming import hamming_distance


class HammingDistanceTests(unittest.TestCase):
    def test_identical_and_complementary_64bit(self):
        zero_hash = "0" * 64
        one_hash = "1" * 64
        self.assertEqual(hamming_distance(zero_hash, zero_hash), 0)
        self.assertEqual(hamming_distance(one_hash, one_hash), 0)
        self.assertEqual(hamming_distance(zero_hash, one_hash), 64)

    def test_known_bit_differences(self):
        a = "01" * 32
        b = "10" * 32
        self.assertEqual(hamming_distance(a, b), 64)

        c = "1" + "0" * 63
        self.assertEqual(hamming_distance("0" * 64, c), 1)
        self.assertEqual(hamming_distance("1010", "1001"), 2)

    def test_invalid_inputs(self):
        invalid_pairs = [
            ("", ""),
            ("0" * 64, "0" * 63),
            ("0101", "01010"),
            ("0120" + "0" * 60, "0" * 64),
            ("01a0" + "0" * 60, "0" * 64),
            (1010, "1010"),
            (None, "0" * 64),
            (["0", "1"], ["0", "1"]),
        ]
        for a, b in invalid_pairs:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                hamming_distance(a, b)


if __name__ == "__main__":
    unittest.main()
