"""Subsequence DTW with inclusive source indices."""

from algorithms import cosine


def subsequence_dtw(query, source):
    """Match the entire query to a contiguous part of the sampled source."""
    if not query or not source:
        raise ValueError("DTW cần hai chuỗi frame không rỗng.")
    distance = cosine.frame_distance

    inf = float("inf")
    n = len(source)
    previous = [0.0] * (n + 1)
    # Carry the traceback origin with each cost instead of storing the full grid.
    starts = list(range(n + 1))
    for frame in query:
        row = [inf]
        origins = [0]
        for j, target in enumerate(source, 1):
            diagonal, up, left = previous[j - 1], previous[j], row[-1]
            best = min(diagonal, up, left)
            if best == diagonal:
                start = starts[j - 1]
            elif best == up:
                start = starts[j]
            else:
                start = origins[-1]
            row.append(best + distance(frame, target))
            origins.append(start)
        previous, starts = row, origins

    end = min(range(1, n + 1), key=previous.__getitem__)
    return {"cost": previous[end] / len(query),
            "start_index": starts[end], "end_index": end - 1}
