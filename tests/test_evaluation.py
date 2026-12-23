import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import evaluation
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
