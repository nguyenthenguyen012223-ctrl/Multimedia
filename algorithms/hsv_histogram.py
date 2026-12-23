"""Joint HSV histogram with 8 x 3 x 3 bins."""

from utils.image_utils import bgr_to_hsv


def hsv_histogram(pixels):
    """Validate BGR pixels and compute L1-normalized 72-bin HSV histogram in one pass."""
    _list = list
    _int = int
    _len = len
    if not isinstance(pixels, _list) or not pixels or not isinstance(pixels[0], _list) or not pixels[0]:
        raise ValueError("Expected a non-empty BGR image")
    width = _len(pixels[0])
    counts = [0] * 72
    for row in pixels:
        if not isinstance(row, _list) or _len(row) != width:
            raise ValueError("Image rows must have equal width")
        for pixel in row:
            if not isinstance(pixel, _list) or _len(pixel) != 3:
                raise ValueError("Each pixel must contain three BGR channels")
            b, g, r = pixel
            if (type(b) is not _int or type(g) is not _int or type(r) is not _int
                    or b < 0 or b > 255 or g < 0 or g > 255 or r < 0 or r > 255):
                raise ValueError("BGR channels must be integers in [0, 255]")
            hue, saturation, value = bgr_to_hsv(b, g, r)
            h = int(hue / 45)
            s = min(2, int(saturation * 3))
            v = min(2, int(value * 3))
            counts[(h * 3 + s) * 3 + v] += 1
    total = width * _len(pixels)
    return [count / total for count in counts]
