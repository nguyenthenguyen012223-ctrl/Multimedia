"""Phân cụm K-Means bằng Python thuần và lập chỉ mục ứng viên video."""

import math
import random


def _is_valid_int(value):
    """Kiểm tra số nguyên hợp lệ (loại trừ bool)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _validate_vector(vector, name="Vector"):
    """Chuyển vector về list float và kiểm tra tính hữu hạn."""
    if isinstance(vector, (str, bytes)) or not hasattr(vector, "__len__"):
        raise ValueError(f"{name} phải là chuỗi số.")
    values = []
    for x in vector:
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise ValueError(f"{name} chỉ được chứa số thực hoặc số nguyên.")
        fx = float(x)
        if not math.isfinite(fx):
            raise ValueError(f"{name} chứa phần tử không hữu hạn.")
        values.append(fx)
    if not values:
        raise ValueError(f"{name} không được rỗng.")
    return values


def l2_normalize(vector):
    """Chuẩn hóa L2 một vector số; vector 0 giữ nguyên toàn 0.0."""
    values = _validate_vector(vector, "Vector")
    scale = max(abs(x) for x in values)
    if scale == 0.0:
        return [0.0] * len(values)
    norm_sq = sum((x / scale) ** 2 for x in values)
    norm = scale * math.sqrt(norm_sq)
    return [x / norm for x in values]


def build_keyframe_vector(frame):
    """Tạo vector đặc trưng keyframe bằng cách nối HSV và LBP đã chuẩn hóa L2 từng khối."""
    if not isinstance(frame, dict) or "hsv" not in frame or "lbp" not in frame:
        raise ValueError("Frame đặc trưng phải là dict chứa 'hsv' và 'lbp'.")
    return l2_normalize(frame["hsv"]) + l2_normalize(frame["lbp"])


def _squared_euclidean(a, b):
    """Tính bình phương khoảng cách Euclidean giữa hai vector cùng chiều."""
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _nearest_centroid(vector, centroids):
    """Tìm chỉ số tâm cụm gần nhất theo khoảng cách Euclidean."""
    best_idx = 0
    best_dist = _squared_euclidean(vector, centroids[0])
    for idx in range(1, len(centroids)):
        dist = _squared_euclidean(vector, centroids[idx])
        if dist < best_dist:
            best_dist = dist
            best_idx = idx
    return best_idx


def _resolve_empty_clusters(vectors, centroids, labels):
    """Khởi tạo lại tâm cho cụm rỗng bằng điểm xa tâm hiện tại nhất."""
    k = len(centroids)
    counts = [0] * k
    for label in labels:
        counts[label] += 1

    changed = False
    for cluster_id in range(k):
        if counts[cluster_id] > 0:
            continue
        # Ưu tiên lấy điểm từ cụm có hơn 1 phần tử để không tạo thêm cụm rỗng.
        candidates = [i for i, label in enumerate(labels) if counts[label] > 1]
        if not candidates:
            candidates = list(range(len(vectors)))
        farthest_idx = max(
            candidates,
            key=lambda i: _squared_euclidean(vectors[i], centroids[labels[i]]),
        )
        old_label = labels[farthest_idx]
        counts[old_label] -= 1
        counts[cluster_id] += 1
        labels[farthest_idx] = cluster_id
        centroids[cluster_id] = list(vectors[farthest_idx])
        changed = True
    return changed


def _compute_centroids(vectors, labels, k, dim):
    """Cập nhật tọa độ các tâm cụm bằng trung bình cộng các điểm thuộc cụm."""
    sums = [[0.0] * dim for _ in range(k)]
    counts = [0] * k
    for vector, label in zip(vectors, labels):
        counts[label] += 1
        target = sums[label]
        for j, value in enumerate(vector):
            target[j] += value
    return [
        [total / counts[c] for total in sums[c]]
        for c in range(k)
    ]


def kmeans(vectors, k, seed=42, max_iter=30):
    """Phân cụm K-Means Euclidean bằng Python thuần, trả về centroids và labels."""
    if isinstance(vectors, (str, bytes)) or not hasattr(vectors, "__len__"):
        raise ValueError("Danh sách vector không hợp lệ.")
    if not vectors:
        raise ValueError("Danh sách vector không được rỗng.")
    if not _is_valid_int(k) or k < 1 or k > len(vectors):
        raise ValueError("Số cụm k phải là số nguyên trong khoảng [1, số vector].")
    if not _is_valid_int(max_iter) or max_iter < 1:
        raise ValueError("max_iter phải là số nguyên dương.")

    data = [_validate_vector(vec, f"Vector[{idx}]") for idx, vec in enumerate(vectors)]
    dim = len(data[0])
    for idx, vec in enumerate(data):
        if len(vec) != dim:
            raise ValueError(f"Vector[{idx}] không cùng số chiều ({len(vec)} != {dim}).")

    rng = random.Random(seed)
    init_indices = rng.sample(range(len(data)), k)
    centroids = [list(data[idx]) for idx in init_indices]

    labels = []
    prev_labels = None
    for _ in range(max_iter):
        new_labels = [_nearest_centroid(vec, centroids) for vec in data]
        relocated = _resolve_empty_clusters(data, centroids, new_labels)
        if not relocated and prev_labels is not None and new_labels == prev_labels:
            labels = new_labels
            break
        centroids = _compute_centroids(data, new_labels, k, dim)
        labels = new_labels
        prev_labels = new_labels

    return {"centroids": centroids, "labels": labels}


def build_video_index(sources, k, seed=42, max_iter=30):
    """Xây dựng chỉ mục K-Means trên keyframe của các video nguồn."""
    if not isinstance(sources, dict) or not sources:
        raise ValueError("sources phải là dict khác rỗng.")
    if not _is_valid_int(k) or k < 1:
        raise ValueError("Số cụm k phải là số nguyên dương.")

    vectors = []
    video_ids = []
    for video_id in sorted(sources):
        record = sources[video_id]
        if not isinstance(record, dict):
            raise ValueError(f"Bản ghi của {video_id} phải là dict.")
        frames = record.get("frames")
        key_indices = record.get("keyframe_indices")
        if not isinstance(frames, list) or not isinstance(key_indices, list):
            raise ValueError(f"Bản ghi của {video_id} thiếu frames hoặc keyframe_indices.")
        for idx in key_indices:
            if not _is_valid_int(idx) or idx < 0 or idx >= len(frames):
                raise ValueError(f"Chỉ số keyframe không hợp lệ cho {video_id}: {idx}")
            vectors.append(build_keyframe_vector(frames[idx]))
            video_ids.append(video_id)

    if not vectors:
        raise ValueError("Không có keyframe nào để lập chỉ mục.")

    effective_k = min(k, len(vectors))
    result = kmeans(vectors, effective_k, seed=seed, max_iter=max_iter)

    buckets = [set() for _ in range(effective_k)]
    for video_id, label in zip(video_ids, result["labels"]):
        buckets[label].add(video_id)

    postings = {str(cluster_id): sorted(buckets[cluster_id]) for cluster_id in range(effective_k)}
    return {"centroids": result["centroids"], "postings": postings}


def select_candidates(query, index, limit):
    """Lọc và xếp hạng video ứng viên dựa trên số lần keyframe truy vấn khớp cụm."""
    if not _is_valid_int(limit) or limit < 1:
        raise ValueError("limit phải là số nguyên dương.")
    if not isinstance(query, dict):
        raise ValueError("query phải là dict theo schema.")
    if not isinstance(index, dict):
        raise ValueError("index phải là dict.")

    centroids = index.get("centroids")
    postings = index.get("postings")
    if not isinstance(centroids, list) or not centroids or not isinstance(postings, dict):
        raise ValueError("index thiếu centroids hoặc postings hợp lệ.")

    frames = query.get("frames")
    if not isinstance(frames, list) or not frames:
        raise ValueError("query thiếu danh sách frames.")

    key_indices = query.get("keyframe_indices")
    if isinstance(key_indices, list) and key_indices:
        query_frames = []
        for idx in key_indices:
            if not _is_valid_int(idx) or idx < 0 or idx >= len(frames):
                raise ValueError(f"Chỉ số keyframe truy vấn không hợp lệ: {idx}")
            query_frames.append(frames[idx])
    else:
        query_frames = frames

    expected_dim = len(centroids[0])
    counts = {}
    for frame in query_frames:
        vec = build_keyframe_vector(frame)
        if len(vec) != expected_dim:
            raise ValueError(
                f"Số chiều vector truy vấn ({len(vec)}) không khớp chỉ mục ({expected_dim})."
            )
        cluster_id = _nearest_centroid(vec, centroids)
        matched_videos = postings.get(str(cluster_id))
        if matched_videos is None:
            matched_videos = postings.get(cluster_id, [])
        for video_id in set(matched_videos):
            counts[video_id] = counts.get(video_id, 0) + 1

    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    candidates = [video_id for video_id, _ in ranked]

    if len(candidates) < limit:
        seen = set(candidates)
        all_videos = sorted(
            {vid for vids in postings.values() for vid in vids}
        )
        for video_id in all_videos:
            if video_id not in seen:
                candidates.append(video_id)
                seen.add(video_id)
                if len(candidates) >= limit:
                    break

    return candidates[:limit]
