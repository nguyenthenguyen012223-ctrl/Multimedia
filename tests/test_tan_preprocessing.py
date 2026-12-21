
"""
Unit Test cho cac module tien xu ly video.

Thanh vien phu trach: Tan
"""

import unittest
import tempfile
import cv2

from pathlib import Path
from unittest.mock import patch, MagicMock

from utils.video_utils import (
    video_metadata,
    video_duration,
    list_videos
)

from algorithms.frame_extraction import extract_frames

from algorithms.shot_detection import (
    gray_histogram,
    histogram_distance,
    detect_shots
)

from algorithms.keyframe_extraction import (
    mean_histogram,
    l1_distance,
    select_keyframes
)


# ==========================================
# 1. TEST VIDEO UTILITIES
# ==========================================

class TestVideoUtils(unittest.TestCase):

    def test_missing_video(self):

        with self.assertRaises(FileNotFoundError):
            video_duration("missing_video.mp4")

    def test_missing_directory(self):

        with self.assertRaises(FileNotFoundError):
            list_videos("missing_directory")

    def test_list_videos(self):

        with tempfile.TemporaryDirectory() as temp:

            directory = Path(temp)

            (directory / "video_001.mp4").touch()
            (directory / "video_002.avi").touch()
            (directory / "readme.txt").touch()

            videos = list_videos(directory)

            self.assertEqual(
                [p.name for p in videos],
                ["video_001.mp4", "video_002.avi"]
            )

    @patch("utils.video_utils.cv2.VideoCapture")
    @patch("utils.video_utils.Path.is_file", return_value=True)
    def test_video_metadata(self, mock_file, mock_capture):

        capture = mock_capture.return_value

        capture.isOpened.return_value = True

        properties = {
            cv2.CAP_PROP_FPS: 30.0,
            cv2.CAP_PROP_FRAME_COUNT: 1800,
            cv2.CAP_PROP_FRAME_WIDTH: 1280,
            cv2.CAP_PROP_FRAME_HEIGHT: 720
        }

        capture.get.side_effect = properties.__getitem__
        capture.read.return_value = (True, MagicMock())

        info = video_metadata("fixture.mp4")

        self.assertEqual(info["fps"], 30.0)
        self.assertEqual(info["frame_count"], 1800)
        self.assertEqual(info["width"], 1280)
        self.assertEqual(info["height"], 720)
        self.assertAlmostEqual(info["duration"], 60.0)

        capture.release.assert_called_once()


# ==========================================
# 2. TEST FRAME EXTRACTION
# ==========================================

class TestFrameExtraction(unittest.TestCase):

    def test_missing_video(self):

        with self.assertRaises(FileNotFoundError):
            list(extract_frames("missing_video.mp4"))

    def test_invalid_sample_fps(self):

        with self.assertRaises(ValueError):
            list(extract_frames("video.mp4", 0))

    @patch("algorithms.frame_extraction.cv2.VideoCapture")
    @patch(
        "algorithms.frame_extraction.Path.is_file",
        return_value=True
    )
    def test_sampling_2_fps(self, mock_file, mock_capture):

        capture = mock_capture.return_value

        capture.isOpened.return_value = True
        capture.get.return_value = 4.0

        frame = MagicMock()
        frame.tolist.return_value = [[[0, 0, 0]]]

        capture.read.side_effect = (
            [(True, frame)] * 8
            + [(False, None)]
        )

        samples = list(
            extract_frames("fixture.mp4", 2)
        )

        self.assertEqual(
            [f["frame_index"] for f in samples],
            [0, 2, 4, 6]
        )

        self.assertEqual(
            [f["timestamp"] for f in samples],
            [0.0, 0.5, 1.0, 1.5]
        )

        self.assertEqual(
            samples[0]["pixels"],
            [[[0, 0, 0]]]
        )

        capture.release.assert_called_once()

    @patch("algorithms.frame_extraction.cv2.VideoCapture")
    @patch(
        "algorithms.frame_extraction.Path.is_file",
        return_value=True
    )
    def test_low_fps(self, mock_file, mock_capture):

        capture = mock_capture.return_value

        capture.isOpened.return_value = True
        capture.get.return_value = 1.0

        frame = MagicMock()
        frame.tolist.return_value = [[[0, 0, 0]]]

        capture.read.side_effect = (
            [(True, frame)] * 3
            + [(False, None)]
        )

        samples = list(
            extract_frames("fixture.mp4", 2)
        )

        self.assertEqual(
            [f["frame_index"] for f in samples],
            [0, 1, 2]
        )

        self.assertEqual(
            [f["timestamp"] for f in samples],
            [0.0, 1.0, 2.0]
        )

    @patch("algorithms.frame_extraction.cv2.VideoCapture")
    @patch(
        "algorithms.frame_extraction.Path.is_file",
        return_value=True
    )
    def test_empty_video(self, mock_file, mock_capture):

        capture = mock_capture.return_value

        capture.isOpened.return_value = True
        capture.get.return_value = 30.0
        capture.read.return_value = (False, None)

        with self.assertRaises(ValueError):
            list(extract_frames("fixture.mp4"))

        capture.release.assert_called_once()


# ==========================================
# 3. TEST SHOT DETECTION
# ==========================================

class TestShotDetection(unittest.TestCase):

    def setUp(self):

        self.black = gray_histogram(
            [[[0, 0, 0]]]
        )

        self.white = gray_histogram(
            [[[255, 255, 255]]]
        )

    def test_histogram_size(self):

        self.assertEqual(len(self.black), 32)

    def test_histogram_normalization(self):

        self.assertAlmostEqual(
            sum(self.black), 1.0
        )

    def test_black_histogram(self):

        self.assertEqual(self.black[0], 1.0)
        self.assertEqual(sum(self.black[1:]), 0.0)

    def test_white_histogram(self):

        self.assertEqual(self.white[31], 1.0)
        self.assertEqual(sum(self.white[:31]), 0.0)

    def test_empty_image(self):

        with self.assertRaises(ValueError):
            gray_histogram([])

    def test_same_histogram(self):

        self.assertAlmostEqual(
            histogram_distance(
                self.black,
                self.black
            ),
            0.0
        )

    def test_different_histograms(self):

        self.assertAlmostEqual(
            histogram_distance(
                self.black,
                self.white
            ),
            1.0
        )

    def test_shot_boundaries(self):

        histograms = [
            self.black,
            self.black,
            self.white,
            self.white,
            self.black
        ]

        self.assertEqual(
            detect_shots(histograms),
            [0, 2, 4]
        )

    def test_empty_frames(self):

        self.assertEqual(
            detect_shots([]),
            []
        )

    def test_single_frame(self):

        self.assertEqual(
            detect_shots([self.black]),
            [0]
        )

    def test_invalid_threshold(self):

        with self.assertRaises(ValueError):
            detect_shots([self.black], -0.5)

    def test_exact_threshold(self):

        middle = [
            (a + b) / 2
            for a, b in zip(
                self.black,
                self.white
            )
        ]

        self.assertEqual(
            detect_shots(
                [self.black, middle],
                0.5
            ),
            [0]
        )


# ==========================================
# 4. TEST KEYFRAME EXTRACTION
# ==========================================

class TestKeyframeExtraction(unittest.TestCase):

    def setUp(self):

        self.black = gray_histogram(
            [[[0, 0, 0]]]
        )

        self.white = gray_histogram(
            [[[255, 255, 255]]]
        )

    def test_mean_histogram(self):

        mean = mean_histogram(
            [self.black, self.white]
        )

        self.assertEqual(len(mean), 32)
        self.assertAlmostEqual(mean[0], 0.5)
        self.assertAlmostEqual(mean[31], 0.5)
        self.assertAlmostEqual(sum(mean), 1.0)

    def test_l1_distance(self):

        self.assertAlmostEqual(
            l1_distance(self.black, self.white),
            2.0
        )

    def test_empty_frames(self):

        self.assertEqual(
            select_keyframes([], []),
            []
        )

    def test_single_frame(self):

        self.assertEqual(
            select_keyframes(
                [self.black],
                [0]
            ),
            [0]
        )

    def test_nearest_mean(self):

        middle = [
            (a + b) / 2
            for a, b in zip(
                self.black,
                self.white
            )
        ]

        histograms = [
            self.black,
            middle,
            self.white
        ]

        self.assertEqual(
            select_keyframes(histograms, [0]),
            [1]
        )

    def test_multiple_shots(self):

        histograms = [
            self.black,
            self.black,
            self.white,
            self.white
        ]

        self.assertEqual(
            select_keyframes(
                histograms,
                [0, 2]
            ),
            [0, 2]
        )

    def test_tie_choose_earliest(self):

        self.assertEqual(
            select_keyframes(
                [self.black, self.white],
                [0]
            ),
            [0]
        )

    def test_invalid_first_boundary(self):

        with self.assertRaises(ValueError):

            select_keyframes(
                [self.black, self.white],
                [1]
            )

    def test_out_of_range_boundary(self):

        with self.assertRaises(ValueError):

            select_keyframes(
                [self.black, self.white],
                [0, 5]
            )

    def test_duplicate_boundaries(self):

        with self.assertRaises(ValueError):

            select_keyframes(
                [self.black, self.white],
                [0, 0]
            )


# ==========================================
# 5. TEST KET HOP CAC THUAT TOAN
# ==========================================

class TestPreprocessingPipeline(unittest.TestCase):

    def test_shot_and_keyframe_pipeline(self):

        black = gray_histogram([[[0, 0, 0]]])
        white = gray_histogram([[[255, 255, 255]]])

        histograms = [
            black,
            black,
            black,
            white,
            white,
            black,
            black
        ]

        boundaries = detect_shots(histograms)

        keyframes = select_keyframes(
            histograms,
            boundaries
        )

        self.assertEqual(boundaries, [0, 3, 5])
        self.assertEqual(keyframes, [0, 3, 5])
        self.assertEqual(
            len(boundaries),
            len(keyframes)
        )


if __name__ == "__main__":

    unittest.main()
