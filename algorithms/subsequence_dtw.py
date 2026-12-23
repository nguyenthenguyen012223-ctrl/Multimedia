"""Subsequence DTW with inclusive source indices."""

from algorithms import cosine
import config


def bounded_dtw(query, source, duration, source_duration):
    """Minimize DTW over feasible time windows, including non-best prefixes."""
    if not query or not source or duration <= 0:
        raise ValueError("DTW cần hai chuỗi frame và thời lượng dương.")
    minimum = duration * config.MIN_DURATION_RATIO
    maximum = duration * config.MAX_DURATION_RATIO
    if source_duration < minimum:
        return None
    m, n = len(query), len(source)
    starts = [f["timestamp"] for f in source]
    ends = [min(source_duration, t + 1/config.SAMPLE_FPS) for t in starts]
    # Reuse each frame distance across overlapping candidate windows.
    costs = [[cosine.frame_distance(q, s) for s in source] for q in query]
    best = None
    inf = float("inf")
    for start, t in enumerate(starts):
        if source_duration - t < minimum:
            break
        stop = start
        while stop < n and ends[stop] - t <= maximum:
            stop += 1
        if stop == start or ends[stop-1] - t < minimum:
            continue
        # Fix the first source frame so a cheap short path cannot displace
        # a valid match ending at the same frame.
        prev = [0.0] + [inf] * (stop-start)
        for row in costs:
            current = [inf]
            for j, cost in enumerate(row[start:stop], 1):
                current.append(cost + min(prev[j-1], prev[j], current[-1]))
            prev = current
        for end in range(start, stop):
            span = ends[end] - t
            if span >= minimum:
                candidate = (prev[end-start+1], abs(span-duration), end, start)
                if best is None or candidate < best:
                    best = candidate
    if best is None:
        return None
    cost, _, end, start = best
    return {"cost": cost/m, "start_index": start, "end_index": end}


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
