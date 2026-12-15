"""Local binary patterns, clockwise from the upper left (bit 0)."""

from utils.image_utils import grayscale


def lbp_histogram(pixels):
    gray = grayscale(pixels)
    height, width = len(gray), len(gray[0])
    if min(width, height) < 3:
        raise ValueError("LBP requires at least a 3x3 image")
    counts = [0] * 256
    for y in range(1, height - 1):
        above, row, below = gray[y - 1], gray[y], gray[y + 1]
        for x in range(1, width - 1):
            center = row[x]
            code = (
                (above[x - 1] >= center)
                | ((above[x] >= center) << 1)
                | ((above[x + 1] >= center) << 2)
                | ((row[x + 1] >= center) << 3)
                | ((below[x + 1] >= center) << 4)
                | ((below[x] >= center) << 5)
                | ((below[x - 1] >= center) << 6)
                | ((row[x - 1] >= center) << 7)
            )
            counts[code] += 1
    total = (height - 2) * (width - 2)
    return [count / total for count in counts]
