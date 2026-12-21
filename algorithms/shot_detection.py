
"""
Module phat hien ranh gioi chuyen canh video.

Thanh vien phu trach: Tan
Thuat toan: Shot Boundary Detection
"""

import math


def gray_histogram(pixels):
    """
    Tinh histogram muc xam 32 bin.

    Dau vao:
        pixels: Ma tran pixel BGR dang list Python.

    Dau ra:
        List gom 32 gia tri da chuan hoa L1.
    """

    if not pixels or not pixels[0]:
        raise ValueError("Anh rong")

    histogram = [0] * 32
    total_pixels = 0

    for row in pixels:

        if len(row) != len(pixels[0]):
            raise ValueError("Ma tran anh khong hop le")

        for pixel in row:

            b, g, r = pixel

            gray = (
                0.299 * r
                + 0.587 * g
                + 0.114 * b
            )

            bin_index = int(gray / 8)

            bin_index = max(
                0, min(31, bin_index)
            )

            histogram[bin_index] += 1

            total_pixels += 1

    return [
        value / total_pixels
        for value in histogram
    ]


def histogram_distance(histogram1, histogram2):
    """
    Tinh khoang cach giua hai histogram.

    Cong thuc:
        D = 0.5 * sum(abs(H1[i] - H2[i]))

    Dau ra:
        Gia tri trong khoang [0, 1]
        voi histogram da chuan hoa.
    """

    if len(histogram1) != 32:
        raise ValueError("Histogram 1 phai co 32 bin")

    if len(histogram2) != 32:
        raise ValueError("Histogram 2 phai co 32 bin")

    distance = 0.5 * sum(
        abs(a - b)
        for a, b in zip(
            histogram1,
            histogram2
        )
    )

    return distance


def detect_shots(histograms, threshold=0.5):
    """
    Phat hien ranh gioi chuyen canh.

    Dau vao:
        histograms: Danh sach histogram chuan hoa.
        threshold: Nguong phat hien chuyen canh.

    Dau ra:
        Danh sach chi so bat dau cac canh.
    """

    if not math.isfinite(threshold):
        raise ValueError("Threshold khong hop le")

    if not 0 <= threshold <= 1:
        raise ValueError(
            "Threshold phai nam trong [0, 1]"
        )

    if not histograms:
        return []

    for histogram in histograms:

        if len(histogram) != 32:
            raise ValueError(
                "Histogram phai co 32 bin"
            )

    boundaries = [0]

    for i in range(1, len(histograms)):

        previous = histograms[i - 1]
        current = histograms[i]

        distance = histogram_distance(
            previous,
            current
        )

        if distance > threshold:

            boundaries.append(i)

    return boundaries
