"""Image primitives for rectangular lists of 8-bit BGR pixels."""


def image_size(pixels):
    """Validate the complete image, including pixels skipped by resize."""
    if not isinstance(pixels, list) or not pixels or not isinstance(pixels[0], list) or not pixels[0]:
        raise ValueError("Expected a non-empty BGR image")
    width = len(pixels[0])
    for row in pixels:
        if not isinstance(row, list) or len(row) != width:
            raise ValueError("Image rows must have equal width")
        for pixel in row:
            if not isinstance(pixel, list) or len(pixel) != 3:
                raise ValueError("Each pixel must contain three BGR channels")
            b, g, r = pixel
            if (type(b) is not int or type(g) is not int or type(r) is not int
                    or not (0 <= b <= 255 and 0 <= g <= 255 and 0 <= r <= 255)):
                raise ValueError("BGR channels must be integers in [0, 255]")
    return width, len(pixels)


def resize(pixels, width, height):
    """Nearest neighbor using the top-left origin."""
    if type(width) is not int or type(height) is not int or min(width, height) < 1:
        raise ValueError("Target dimensions must be positive integers")
    w, h = image_size(pixels)
    columns = [x * w // width for x in range(width)]
    return [[pixels[y * h // height][x].copy() for x in columns] for y in range(height)]


def grayscale(pixels):
    image_size(pixels)
    # Integer weights preserve equality of pixels with identical luminance.
    return [[(114 * b + 587 * g + 299 * r) / 1000 for b, g, r in row] for row in pixels]


def bgr_to_hsv(b, g, r):
    """Convert validated channels to H in degrees and S,V in [0,1]."""
    peak = max(r, g, b)
    delta = peak - min(r, g, b)
    if not delta:
        return 0.0, 0.0, peak / 255
    if peak == r:
        hue = ((g - b) / delta) % 6
    elif peak == g:
        hue = (b - r) / delta + 2
    else:
        hue = (r - g) / delta + 4
    return hue * 60, delta / peak, peak / 255
