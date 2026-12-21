
"""
Module trich xuat khung hinh dai dien.

Thanh vien phu trach: Tan
Thuat toan: Keyframe Extraction
"""

import math


def mean_histogram(histograms):
    """
    Tinh histogram trung binh cua mot canh.

    Dau vao:
        Danh sach histogram 32 bin.

    Dau ra:
        Histogram trung binh 32 bin.
    """

    if not histograms:
        raise ValueError("Danh sach histogram rong")

    mean = [0.0] * 32

    for histogram in histograms:

        if len(histogram) != 32:
            raise ValueError("Histogram phai co 32 bin")

        for j in range(32):
            mean[j] += histogram[j]

    count = len(histograms)

    return [
        value / count
        for value in mean
    ]


def l1_distance(histogram1, histogram2):
    """
    Tinh khoang cach L1 giua hai histogram.
    """

    if len(histogram1) != 32 or len(histogram2) != 32:
        raise ValueError("Histogram phai co 32 bin")

    return sum(
        abs(a - b)
        for a, b in zip(
            histogram1,
            histogram2
        )
    )


def select_keyframes(histograms, boundaries):
    """
    Lua chon mot keyframe dai dien cho moi canh.

    Dau vao:
        histograms: Danh sach histogram cua cac frame.
        boundaries: Chi so bat dau cac canh.

    Dau ra:
        Danh sach chi so keyframe trong chuoi lay mau.
    """

    if not histograms:

        if boundaries:
            raise ValueError("Khong co frame nhung co boundary")

        return []

    frame_count = len(histograms)

    for histogram in histograms:

        if len(histogram) != 32:
            raise ValueError("Histogram phai co 32 bin")

    if not boundaries or boundaries[0] != 0:
        raise ValueError("Boundary dau tien phai la 0")

    if any(type(i) is not int for i in boundaries):
        raise ValueError("Boundary phai la so nguyen")

    if boundaries != sorted(set(boundaries)):
        raise ValueError("Boundaries phai tang dan")

    if any(i < 0 or i >= frame_count for i in boundaries):
        raise ValueError("Boundary nam ngoai chuoi frame")

    limits = list(boundaries) + [frame_count]

    keyframes = []

    for start, end in zip(limits, limits[1:]):

        shot_histograms = histograms[start:end]

        average = mean_histogram(shot_histograms)

        best_index = start
        best_distance = float("inf")

        for index in range(start, end):

            distance = l1_distance(
                histograms[index],
                average
            )

            if distance < best_distance and not math.isclose(
                distance,
                best_distance,
                rel_tol=1e-12,
                abs_tol=1e-12
            ):

                best_distance = distance
                best_index = index

        keyframes.append(best_index)

    return keyframes
