"""Image primitives for rectangular lists of 8-bit BGR pixels."""


def image_size(pixels):
    """Validate the complete image, including pixels skipped by resize."""
    _list = list
    _int = int
    _len = len
    if not isinstance(pixels, _list) or not pixels or not isinstance(pixels[0], _list) or not pixels[0]:
        raise ValueError("Expected a non-empty BGR image")
    width = _len(pixels[0])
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
    return width, _len(pixels)


def resize(pixels, width, height):
    """Nearest neighbor using the top-left origin."""
    if type(width) is not int or type(height) is not int or min(width, height) < 1:
        raise ValueError("Target dimensions must be positive integers")
    w, h = image_size(pixels)
    columns = [x * w // width for x in range(width)]
    return [[pixels[y * h // height][x].copy() for x in columns] for y in range(height)]


def grayscale(pixels):
    """Validate BGR pixels and convert to grayscale in a single pass."""
    _list = list
    _int = int
    _len = len
    if not isinstance(pixels, _list) or not pixels or not isinstance(pixels[0], _list) or not pixels[0]:
        raise ValueError("Expected a non-empty BGR image")
    width = _len(pixels[0])
    result = []
    for row in pixels:
        if not isinstance(row, _list) or _len(row) != width:
            raise ValueError("Image rows must have equal width")
        gray_row = []
        for pixel in row:
            if not isinstance(pixel, _list) or _len(pixel) != 3:
                raise ValueError("Each pixel must contain three BGR channels")
            b, g, r = pixel
            if (type(b) is not _int or type(g) is not _int or type(r) is not _int
                    or b < 0 or b > 255 or g < 0 or g > 255 or r < 0 or r > 255):
                raise ValueError("BGR channels must be integers in [0, 255]")
            # Integer weights preserve equality of pixels with identical luminance.
            gray_row.append((114 * b + 587 * g + 299 * r) / 1000)
        result.append(gray_row)
    return result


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
