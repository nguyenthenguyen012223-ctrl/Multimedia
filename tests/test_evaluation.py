import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import evaluation
import prepare_queries
from algorithms.frame_extraction import _sample_pixels
from utils.image_utils import resize


class EvaluationTests(unittest.TestCase):
    label = dict(query="q.mp4", source="a.mp4", start_time=1, end_time=5)

    def test_rank_and_overlap(self):
        hits = [{"video_id": "b.mp4"}, dict(video_id="a.mp4", start_time=2, end_time=6)]
        row = evaluation.measure(self.label, hits)
        self.assertEqual((row["rank"], row["hit1"], row["hit5"]), (2, 0, 1))
        self.assertEqual((row["start_error"], row["end_error"]), (1, 1))
        self.assertAlmostEqual(row["iou"], 3 / 5)
        self.assertEqual(row["precision5"], 0.2)

    def test_miss_and_error(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(evaluation, "build_index", return_value={}),
            patch.object(
                evaluation, "search", side_effect=[[], ValueError("bad clip")]
            ) as search,
        ):
            root = Path(directory)
            with patch("builtins.print"):
                report = evaluation.evaluate([self.label], root, root, root)
            self.assertEqual(
                [c.kwargs["use_index"] for c in search.call_args_list], [True, False]
            )
            self.assertEqual(report["full"]["errors"], 1)
            self.assertIsNone(report["indexed"]["iou"])
            self.assertEqual(report["indexed"]["miss_rate"], 1)
            self.assertIn(
                "bad clip", (root / "per_query.csv").read_text(encoding="utf-8-sig")
            )

    def test_fast_sampling(self):
        frame = memoryview(bytes(range(105))).cast("B", shape=(5, 7, 3))
        for size in (4, 64):
            small = _sample_pixels(frame, size)
            self.assertEqual(small, resize(frame.tolist(), size, size))
            self.assertEqual(
                resize(small, size // 2, size // 2),
                resize(frame.tolist(), size // 2, size // 2),
            )

    def test_cli_returns_nonzero_when_no_valid_runs_and_keeps_csv(self):
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(evaluation, "build_index", return_value={"video_count": 1}),
            patch.object(
                evaluation, "search", side_effect=ValueError("Không tìm thấy video truy vấn")
            ),
        ):
            root = Path(directory)
            gt_path = root / "gt.json"
            gt_path.write_text(json.dumps([self.label]), encoding="utf-8")
            query_dir = root / "queries"
            query_dir.mkdir()
            out_dir = root / "out"

            with patch("sys.stdout", new_callable=io.StringIO), patch(
                "sys.stderr", new_callable=io.StringIO
            ) as err:
                code = evaluation.main(
                    [
                        "--video-dir",
                        str(root),
                        "--query-dir",
                        str(query_dir),
                        "--ground-truth",
                        str(gt_path),
                        "--output",
                        str(out_dir),
                    ]
                )
            self.assertEqual(code, 1)
            self.assertIn("Không có lượt truy vấn hợp lệ", err.getvalue())
            self.assertTrue((out_dir / "per_query.csv").is_file())
            self.assertTrue((out_dir / "metrics_summary.json").is_file())

    def test_evaluate_rejects_missing_query_dir(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                evaluation.evaluate([self.label], root / "missing", root, root)


class PrepareQueriesTests(unittest.TestCase):
    item = dict(query="query_001.mp4", source="video_001.mp4", start_time=1.0, end_time=3.0)

    def test_missing_and_unopenable_source_raise_clear_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources = root / "videos"
            queries = root / "queries"
            sources.mkdir()

            with self.assertRaises(FileNotFoundError):
                prepare_queries.make(self.item, source_dir=sources, query_dir=queries)

            (sources / "video_001.mp4").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "Không thể mở video nguồn"):
                prepare_queries.make(self.item, source_dir=sources, query_dir=queries)

    def test_existing_zero_byte_clip_rejected_and_valid_clip_skipped(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sources = root / "videos"
            queries = root / "queries"
            sources.mkdir()
            queries.mkdir()

            empty_clip = queries / "query_001.mp4"
            empty_clip.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "rỗng hoặc hỏng"):
                prepare_queries.make(self.item, source_dir=sources, query_dir=queries)
            # Không tự ý ghi đè hay xóa tệp sẵn có.
            self.assertTrue(empty_clip.exists())
            self.assertEqual(empty_clip.stat().st_size, 0)

            with patch.object(prepare_queries, "is_valid_clip", return_value=True):
                prepare_queries.make(self.item, source_dir=sources, query_dir=queries)
