"""Compare indexed and full retrieval against separately supplied labels."""

import argparse
import csv
import json
import os
import platform
import sys
from pathlib import Path
from time import perf_counter

import config
from retrieval import build_index, search


def measure(truth, results):
    row = dict(
        top1=results[0]["video_id"] if results else "",
        rank=None,
        hit1=0,
        hit5=0,
        precision5=0.0,
        start_error=None,
        end_error=None,
        iou=None,
        start=None,
        end=None,
    )
    for rank, match in enumerate(results[:5], 1):
        if match["video_id"] != truth["source"]:
            continue
        a, b = truth["start_time"], truth["end_time"]
        x, y = match["start_time"], match["end_time"]
        overlap = max(0, min(b, y) - max(a, x))
        row.update(
            rank=rank,
            hit1=int(rank == 1),
            hit5=1,
            precision5=1 / 5,
            start_error=abs(a - x),
            end_error=abs(b - y),
            start=x,
            end=y,
            iou=overlap / (max(b, y) - min(a, x)),
        )
        break
    return row


def summarize(rows):
    def average(key):
        values = [r[key] for r in rows if r[key] is not None]
        return sum(values) / len(values) if values else None

    return dict(
        count=len(rows),
        errors=sum(bool(r["error"]) for r in rows),
        found=sum(r["hit5"] for r in rows),
        miss_rate=1 - average("hit5"),
        **{
            key: average(key)
            for key in (
                "hit1",
                "hit5",
                "precision5",
                "start_error",
                "end_error",
                "iou",
                "seconds",
            )
        },
    )


def has_valid_runs(report):
    """Kiểm tra có ít nhất một lượt truy vấn không lỗi trong kết quả đánh giá."""
    return any(
        report[mode]["count"] > report[mode]["errors"]
        for mode in ("indexed", "full")
        if mode in report
    )


def evaluate(labels, query_dir, video_dir, output):
    if not labels:
        raise ValueError("Danh sách truy vấn rỗng.")
    query_dir = Path(query_dir)
    video_dir = Path(video_dir)
    output = Path(output)
    if not query_dir.is_dir():
        raise ValueError(f"Không tìm thấy thư mục truy vấn: {query_dir}")
    started = perf_counter()
    metadata = build_index(video_dir)
    report = dict(
        build_seconds=perf_counter() - started,
        index=metadata,
        cache="Reused where valid, warmed before both modes",
        platform=platform.platform(),
        cpu=platform.processor(),
        threads=os.cpu_count(),
        python=platform.python_version(),
        sample_fps=config.SAMPLE_FPS,
        candidate_limit=config.CANDIDATE_LIMIT,
    )
    rows = []
    for mode in ("indexed", "full"):
        batch = []
        for label in labels:
            error = ""
            started = perf_counter()
            try:
                results = search(
                    query_dir / label["query"],
                    video_dir,
                    top_k=5,
                    use_index=mode == "indexed",
                )
            except (ValueError, OSError, RuntimeError) as exc:
                error, results = str(exc), []
            elapsed = perf_counter() - started
            batch.append(
                dict(
                    mode=mode,
                    **label,
                    seconds=elapsed,
                    error=error,
                    **measure(label, results),
                )
            )
        report[mode] = summarize(batch)
        rows.extend(batch)
        print(mode, report[mode], flush=True)
    output.mkdir(parents=True, exist_ok=True)
    with (output / "per_query.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (output / "metrics_summary.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--video-dir", type=Path, default=config.VIDEO_DIR)
    parser.add_argument(
        "--ground-truth", type=Path, default=config.ROOT / "data/ground_truth.json"
    )
    parser.add_argument("--query-dir", type=Path, default=config.ROOT / "data/queries")
    parser.add_argument("--output", type=Path, default=config.ROOT / "results")
    args = parser.parse_args(argv)
    labels = json.loads(args.ground_truth.read_text(encoding="utf-8-sig"))
    report = evaluate(labels, args.query_dir, args.video_dir, args.output)
    if not has_valid_runs(report):
        print(
            "Lỗi: Không có lượt truy vấn hợp lệ nào (xem per_query.csv để chẩn đoán).",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
