"""Coordinate source feature caching, candidate selection and DTW ranking."""

import hashlib
from pathlib import Path

import config
from algorithms import (frame_extraction, hsv_histogram, keyframe_extraction,
                        kmeans, lbp, phash, shot_detection)
from algorithms.subsequence_dtw import bounded_dtw
from utils import storage, video_utils


def _require(module, name):
    fn = getattr(module, name, None)
    if not callable(fn):
        raise RuntimeError(f"Thiếu {module.__name__}.{name}")
    return fn


def _extract(path):
    extract = _require(frame_extraction, "extract_frames")
    histogram = _require(shot_detection, "gray_histogram")
    hsv = _require(hsv_histogram, "hsv_histogram")
    texture = _require(lbp, "lbp_histogram")
    hash_frame = _require(phash, "phash")
    duration = _require(video_utils, "video_duration")(path)
    frames, histograms = [], []
    # Sampling 64 -> 32 on every second pixel matches direct 32x32 sampling.
    for sample in extract(path, config.SAMPLE_FPS, output_size=config.IMAGE_SIZE):
        pixels = sample["pixels"]
        histograms.append(histogram(pixels))
        frames.append({
            "frame_index": sample["frame_index"],
            "timestamp": sample["timestamp"],
            "hsv": hsv(pixels),
            "lbp": texture(pixels),
            "phash": hash_frame(sample["pixels"]),
        })
    if not frames or duration <= frames[-1]["timestamp"]:
        raise ValueError(f"Video rỗng hoặc thời lượng không hợp lệ: {path}")
    boundaries = _require(shot_detection, "detect_shots")(histograms, config.SHOT_THRESHOLD)
    keys = _require(keyframe_extraction, "select_keyframes")(histograms, boundaries)
    if not keys or any(i < 0 or i >= len(frames) for i in keys):
        raise ValueError(f"Keyframe không hợp lệ: {path}")
    return {"video_id": path.name, "duration": duration, "frames": frames,
            "keyframe_indices": keys, "schema_version": config.SCHEMA_VERSION}


def _cached(path, signature, compute):
    read = _require(storage, "load_json")
    if path.is_file():
        try:
            record = read(path)
        except (ValueError, FileNotFoundError):
            record = None
        if (isinstance(record, dict) and record.get("signature") == signature
                and isinstance(record.get("data"), dict)):
            return record["data"]
    data = compute()
    path.parent.mkdir(parents=True, exist_ok=True)
    _require(storage, "save_json")(path, {"signature": signature, "data": data})
    return data


def _sources(video_dir, use_index):
    directory = (config.ROOT / video_dir).resolve()
    if not directory.is_dir():
        raise ValueError(f"Không tìm thấy thư mục: {directory}")
    paths = sorted(p for p in directory.iterdir()
                   if p.is_file() and p.suffix.lower() in config.VIDEO_EXTENSIONS)
    if not paths:
        raise ValueError(f"Thư mục không có video: {directory}")

    namespace = hashlib.sha256(str(directory).encode()).hexdigest()
    params = {"schema_version": config.SCHEMA_VERSION, "fps": config.SAMPLE_FPS,
              "size": config.IMAGE_SIZE, "phash_size": config.PHASH_SIZE,
              "threshold": config.SHOT_THRESHOLD}
    sources, fingerprints = {}, {}
    for path in paths:
        stat = path.stat()
        fingerprints[path.name] = [stat.st_size, stat.st_mtime_ns]
        signature = {**params, "file": fingerprints[path.name]}
        cache = config.FEATURE_DIR / namespace / (path.name + ".json")
        sources[path.name] = _cached(cache, signature, lambda p=path: _extract(p))
    if not use_index:
        return sources, None

    def fit():
        count = sum(len(s["keyframe_indices"]) for s in sources.values())
        return _require(kmeans, "build_video_index")(sources, min(config.K, count), config.SEED)

    signature = {**params, "files": fingerprints, "k": config.K, "seed": config.SEED}
    index = _cached(config.INDEX_DIR / (namespace + ".json"), signature, fit)
    return sources, index


def build_index(video_dir):
    """Prepare or reuse the source-only index."""
    sources, index = _sources(video_dir, True)
    return {"video_count": len(sources), "cluster_count": len(index["centroids"]),
            "schema_version": config.SCHEMA_VERSION}


def _match(query, source):
    frames = source["frames"]
    match = bounded_dtw(query["frames"], frames, query["duration"], source["duration"])
    if match is None:
        return None
    cost = match["cost"]
    end = frames[match["end_index"]]["timestamp"] + 1 / config.SAMPLE_FPS
    return {"video_id": source["video_id"], "score": 1 / (1 + cost),
            "start_time": frames[match["start_index"]]["timestamp"],
            "end_time": min(source["duration"], end), "cost": cost}


def search(query_path, video_dir, top_k=5, use_index=True, *, mode="original"):
    """Return up to five distinct matches, sorted by cost then video ID."""
    if mode not in ("original", "similar"):
        raise ValueError("Chế độ tìm kiếm không hợp lệ.")
    threshold = config.MIN_MATCH_SCORE if mode == "original" else config.MIN_SIMILAR_SCORE
    if type(top_k) is not int or top_k < 1:
        raise ValueError("top_k phải là số nguyên dương.")
    path = config.ROOT / query_path
    if not path.is_file():
        raise ValueError(f"Không tìm thấy video truy vấn: {path}")
    sources, index = _sources(video_dir, use_index)
    query = _extract(path)
    ids = sorted(sources)
    if use_index:
        limit = min(len(ids), config.CANDIDATE_LIMIT)
        selected = _require(kmeans, "select_candidates")(query, index, limit)
        ids = list(dict.fromkeys(i for i in [*selected, *ids] if i in sources))[:limit]
    matches = (_match(query, sources[i]) for i in ids)
    results = [r for r in matches if r is not None and r["score"] >= threshold]
    results.sort(key=lambda result: (result["cost"], result["video_id"]))
    return results[:min(top_k, config.TOP_K)]
