"""64-bit perceptual hash from low-frequency orthonormal DCT-II coefficients."""

from math import cos, pi, sqrt

from utils.image_utils import grayscale, resize

_SIZE = 32
_BASIS = tuple(
    tuple(sqrt((1 if k == 0 else 2) / _SIZE) * cos(pi * (2 * x + 1) * k / (2 * _SIZE))
          for x in range(_SIZE))
    for k in range(8)
)


def _project(values):
    return [sum(a * b for a, b in zip(values, basis)) for basis in _BASIS]


def _low_frequencies(gray):
    rows = [_project(row) for row in gray]
    columns = [_project(column) for column in zip(*rows)]
    # Suppress roundoff before comparing mathematically equal coefficients.
    return [round(value, 10) for row in zip(*columns) for value in row]


def phash(pixels):
    gray = grayscale(resize(pixels, _SIZE, _SIZE))
    coefficients = _low_frequencies(gray)
    median = sorted(coefficients[1:])[31]
    return "".join("1" if value > median else "0" for value in coefficients)
