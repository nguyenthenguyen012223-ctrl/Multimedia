"""Cosine similarity and weighted distance between sampled video frames."""

from algorithms import hamming
from config import WEIGHTS


def cosine_similarity(a, b):
    """Return cosine in [-1, 1], or zero if either vector has zero norm."""
    if len(a) != len(b):
        raise ValueError("Hai vector phải cùng số chiều.")
    # Chia từng vector cho phần tử có trị tuyệt đối lớn nhất để tránh tràn số.
    scale_a = scale_b = 0
    infinity = float("inf")
    for x, y in zip(a, b):
        if not (abs(x) < infinity and abs(y) < infinity):
            raise ValueError("Các phần tử vector phải hữu hạn.")
        scale_a = max(scale_a, abs(x))
        scale_b = max(scale_b, abs(y))
    if not scale_a or not scale_b:
        return 0.0

    dot = square_a = square_b = 0.0
    for x, y in zip(a, b):
        x, y = x / scale_a, y / scale_b
        dot += x * y
        square_a += x * x
        square_b += y * y

    similarity = dot / ((square_a * square_b) ** 0.5)
    return max(-1.0, min(1.0, similarity))


def frame_distance(a, b):
    """Compare two frames using nonnegative HSV/LBP histograms and 64-bit pHash."""
    if not hasattr(hamming, "hamming_distance"):
        raise RuntimeError("Thiếu algorithms.hamming.hamming_distance")
    if len(a["phash"]) != 64 or len(b["phash"]) != 64:
        raise ValueError("pHash phải có 64 bit.")
    hsv = cosine_similarity(a["hsv"], b["hsv"])
    lbp = cosine_similarity(a["lbp"], b["lbp"])
    bits = hamming.hamming_distance(a["phash"], b["phash"])
    return (WEIGHTS["hsv"] * (1 - hsv)
            + WEIGHTS["lbp"] * (1 - lbp)
            + WEIGHTS["phash"] * bits / 64)
