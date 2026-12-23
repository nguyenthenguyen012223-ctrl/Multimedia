import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from interface import VideoRetrievalApp
from video_player import Decoder, PairDecoder, Player, clock, preview


class PlayerTests(unittest.TestCase):
    def test_pair_respects_exclusive_end_and_reuses_frames(self):
        pair = PairDecoder(Path("source.mp4"), 2, 3)
        pair.left, pair.right = Mock(), Mock()
        pair.left.open.return_value = (30, 30)
        pair.right.open.return_value = (10, 100)
        pair.open(Path("q.mp4"))
        self.assertEqual(pair.read(0)[2], 2)
        self.assertEqual(pair.read(15)[2], 2.5)
        self.assertEqual(pair.read(29)[2], 2.9)
        self.assertEqual(pair.read(28)[2], 2.9)
        self.assertEqual(pair.right.read.call_count, 3)
        pair.close()
        pair.left.close.assert_called_once()
        pair.right.close.assert_called_once()

    def test_seek_limits_and_pause(self):
        player = Mock(fps=25, count=250, duration=10, playing=False, caption="Test")
        Player.seek(player, -5)
        self.assertEqual(player.pending, 0)
        Player.seek(player, 20)
        self.assertEqual(player.pending, 249)
        Player.seek(player, 4.2)
        self.assertEqual(player.pending, 105)
        self.assertFalse(player.playing)
        self.assertEqual(clock(65.4), "01:05.4")

    def test_preview_rgb(self):
        frame = memoryview(bytes([0, 10, 255])).cast("B", shape=(1, 1, 3))
        # Standard memoryviews do not support multidimensional slicing.
        fake = unittest.mock.MagicMock(shape=frame.shape)
        fake.__getitem__.return_value = frame
        self.assertTrue(preview(fake).endswith(bytes([255, 10, 0])))

    @patch("video_player.preview", return_value=b"frame")
    def test_backward_seek(self, _preview):
        decoder = Decoder()
        decoder.cap = Mock()
        decoder.cap.read.return_value = True, object()
        decoder.next_frame = 40
        decoder.read(10)
        decoder.read(11)
        decoder.cap.set.assert_called_once()
        self.assertEqual(decoder.next_frame, 12)
        decoder.close()
        decoder.cap.release.assert_called_once()

    def test_result_uses_original_folder_and_start(self):
        app = Mock()
        app.tree.selection.return_value = ["id"]
        app._result_dir = Path("videos").resolve()
        app._row_data = {"id": dict(video_id="a.mp4", start_time=2.5, end_time=4)}
        VideoRetrievalApp.open_selected_result(app)
        app._preview.assert_called_once_with(app._result_dir / "a.mp4", 2.5, 4)
