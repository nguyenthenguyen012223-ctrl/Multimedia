"""Synthetic fixtures only. No video decoding or real index fitting."""

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import config
import interface
import main
import retrieval as r
from algorithms import cosine
from algorithms.subsequence_dtw import subsequence_dtw, bounded_dtw


class DtwTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(cosine, "frame_distance",
                                       lambda a, b: float(a != b), create=True))

    def test_positions(self):
        for i, source in enumerate(["abcxx", "xabcx", "xxabc"]):
            with self.subTest(source=source):
                self.assertEqual(subsequence_dtw("abc", source),
                                 {"start_index": i, "end_index": i + 2, "cost": 0})

    def test_empty(self):
        for args in [("", "a"), ("a", "")]:
            with self.assertRaises(ValueError):
                subsequence_dtw(*args)

    def test_duration_bounds(self):
        frames = [{"timestamp": i/2} for i in range(10)]
        self.assertIsNone(bounded_dtw(frames, frames[:6], 5, 3))
        # A single perfect frame cannot explain a five-second query.
        match = bounded_dtw([frames[0]]*10, frames, 5, 5)
        self.assertEqual(match["end_index"] - match["start_index"] + 1, 7)
        self.assertGreater(match["cost"], 0)

    def test_window_upper_limit(self):
        frames = [{"timestamp": i/2} for i in range(20)]
        match = bounded_dtw(frames, frames, 5, 10)
        self.assertLessEqual(match["end_index"] - match["start_index"] + 1, 13)

    def test_short_source(self):
        self.assertEqual(subsequence_dtw("aab", "a"),
                         {"start_index": 0, "end_index": 0, "cost": 1 / 3})

    def test_warp(self):
        self.assertEqual(subsequence_dtw("abc", "xabbcx"),
                         {"start_index": 1, "end_index": 4, "cost": 0})
        self.assertEqual(subsequence_dtw("abbc", "xabc")["cost"], 0)

    def test_diagonal_and_earliest_end(self):
        self.assertEqual(subsequence_dtw("aab", "aaabaab"),
                         {"start_index": 1, "end_index": 3, "cost": 0})


class BackendTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.videos = root / "videos"
        self.videos.mkdir()
        self.query = root / "query.mp4"
        self.query.write_text("bc")
        for name in "bacdef":
            (self.videos / (name + ".mp4")).write_text("abc" if name != "a" else "xxx")
        self.enterContext(patch.multiple(config, FEATURE_DIR=root / "features",
                                         INDEX_DIR=root / "index"))

        def stub(module, name, fn):
            return self.enterContext(patch.object(module, name, create=True, side_effect=fn))

        def samples(path, fps, *, output_size=None):
            for i, c in enumerate(path.read_text()):
                yield {"pixels": c, "timestamp": 0.01 + i / fps, "frame_index": i * 15}

        self.extract = stub(r.frame_extraction, "extract_frames", samples)
        stub(r.video_utils, "video_duration", lambda p: 0.9 if p == self.query else 1.2)
        stub(r.shot_detection, "gray_histogram", lambda p: [1])
        stub(r.shot_detection, "detect_shots", lambda h, t: [0])
        stub(r.keyframe_extraction, "select_keyframes", lambda h, b: [0])
        stub(r.hsv_histogram, "hsv_histogram", lambda p: [ord(p)] * 72)
        stub(r.lbp, "lbp_histogram", lambda p: [0] * 256)
        stub(r.phash, "phash", lambda p: "0" * 64)
        stub(cosine, "frame_distance", lambda a, b: float(a["hsv"] != b["hsv"]))
        stub(r.storage, "load_json", lambda p: json.loads(p.read_text()))
        stub(r.storage, "save_json", lambda p, d: p.write_text(json.dumps(d)))
        self.fit = stub(r.kmeans, "build_video_index",
                        lambda sources, k, seed: {"centroids": [[]] * k, "postings": {}})
        self.select = stub(r.kmeans, "select_candidates", lambda q, idx, n: ["f.mp4"] * 2)

    def test_full_scan(self):
        results = r.search(self.query, self.videos, 10, False)
        self.assertEqual([x["video_id"] for x in results], [c + ".mp4" for c in "bcdef"])
        self.assertEqual(results[0], {"video_id": "b.mp4", "score": 1,
                                     "start_time": 0.51, "end_time": 1.2, "cost": 0})
        self.fit.assert_not_called()
        self.select.assert_not_called()

    def test_candidates(self):
        with patch.object(config, "CANDIDATE_LIMIT", 2):
            results = r.search(self.query, self.videos)
        self.assertEqual([x["video_id"] for x in results], ["f.mp4"])
        self.assertNotIn(self.query.name, self.fit.call_args.args[0])

    def test_no_match(self):
        self.query.write_text("zz")
        for mode in (True, False):
            self.assertEqual(r.search(self.query, self.videos, use_index=mode), [])

    def test_search_modes(self):
        with patch.object(r, "_match", return_value={"cost": 0.25, "score": 0.8,
                                                     "video_id": "a.mp4"}):
            self.assertEqual(r.search(self.query, self.videos), [])
            self.assertEqual(r.search(self.query, self.videos, 1, mode="similar")[0]["score"], 0.8)
        with self.assertRaises(ValueError):
            r.search(self.query, self.videos, mode="invalid")

    def test_cache(self):
        self.assertEqual(r.build_index(self.videos)["cluster_count"], 6)
        r.build_index(self.videos)
        self.assertEqual(self.extract.call_count, 6)
        self.fit.assert_called_once()
        (self.videos / "a.mp4").write_text("bc")
        r.build_index(self.videos)
        self.assertEqual(self.extract.call_count, 7)
        self.assertEqual(self.fit.call_count, 2)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            r.search(self.query, self.videos, 0)
        with self.assertRaises(ValueError):
            r.search("missing.mp4", self.videos)
        self.query.write_text("")
        with self.assertRaises(ValueError):
            r.search(self.query, self.videos)

    def test_cli(self):
        with patch("sys.stdout", new_callable=io.StringIO) as out:
            main.main(["--query", str(self.query), "--video-dir", str(self.videos),
                       "--top-k", "1", "--no-index"])
        self.assertEqual(len(json.loads(out.getvalue())), 1)
        self.fit.assert_not_called()

    def test_gui_callbacks(self):
        with patch.object(interface, "run_gui", create=True) as run:
            main.main(["--gui"])
            run.assert_called_once_with(r.build_index, r.search)
