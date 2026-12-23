"""Joint HSV histogram with 8 x 3 x 3 bins."""

from utils.image_utils import bgr_to_hsv, image_size


def hsv_histogram(pixels):
    width, height = image_size(pixels)
    counts = [0] * 72
    for row in pixels:
        for pixel in row:
            hue, saturation, value = bgr_to_hsv(*pixel)
            h = int(hue / 45)
            s = min(2, int(saturation * 3))
            v = min(2, int(value * 3))
            counts[(h * 3 + s) * 3 + v] += 1
    return [count / (width * height) for count in counts]
