"""Run from project root with python -m tests.benchmark_visual_features."""

from time import perf_counter

from tests.test_visual_features import hsv_histogram, lbp_histogram, pattern, phash


def benchmark(width, height):
    image = pattern(width, height)
    functions = (hsv_histogram, lbp_histogram, phash)
    for fn in functions:
        fn(image)
    samples = []
    for _ in range(7):
        start = perf_counter()
        durations = []
        for fn in functions:
            before = perf_counter()
            fn(image)
            durations.append((perf_counter() - before) * 1000)
        samples.append(durations + [(perf_counter() - start) * 1000])
    print(f"{width}x{height}", *(f"{sorted(values)[3]:.2f}" for values in zip(*samples)))


if __name__ == "__main__":
    print("Median ms/frame: HSV LBP pHash total")
    for dimensions in ((160, 90), (320, 180), (640, 360)):
        benchmark(*dimensions)
