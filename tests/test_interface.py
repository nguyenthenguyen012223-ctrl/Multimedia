"""Kiểm thử đơn vị cho interface.py (bảng kết quả, callback, thread + queue, mở video)."""

import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

import interface


def _pump_until(root, predicate, timeout=2.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        root.update()
        if predicate():
            return True
        time.sleep(0.02)
    return False


class InterfaceLogicTests(unittest.TestCase):
    def test_format_results_for_table(self):
        rows = interface.format_results_for_table(
            [
                {
                    "video_id": "video_003.mp4",
                    "score": 0.91234,
                    "start_time": 12.5,
                    "end_time": 18.0,
                    "cost": 0.096,
                }
            ]
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["rank"], 1)
        self.assertEqual(rows[0]["video_id"], "video_003.mp4")
        self.assertEqual(rows[0]["score"], "0.9123")
        self.assertEqual(rows[0]["start_time"], "12.50")
        self.assertEqual(rows[0]["end_time"], "18.00")
        self.assertEqual(rows[0]["cost"], "0.0960")
        self.assertEqual(interface.format_results_for_table([]), [])

        with self.assertRaises(ValueError):
            interface.format_results_for_table([{"video_id": "x.mp4"}])

    def test_open_video_file_cross_platform(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "clip.mp4"
            video.write_bytes(b"fake")

            with patch("interface.sys.platform", "win32"), patch(
                "interface.os.startfile", create=True
            ) as mock_start:
                interface.open_video_file(video)
                mock_start.assert_called_once_with(str(video))

            with patch("interface.sys.platform", "darwin"), patch(
                "interface.subprocess.Popen"
            ) as mock_popen:
                interface.open_video_file(video)
                mock_popen.assert_called_once_with(["open", str(video)])
                self.assertNotIn("shell", mock_popen.call_args.kwargs)

            with patch("interface.sys.platform", "linux"), patch(
                "interface.subprocess.Popen"
            ) as mock_popen:
                interface.open_video_file(video)
                mock_popen.assert_called_once_with(["xdg-open", str(video)])
                self.assertNotIn("shell", mock_popen.call_args.kwargs)

            with self.assertRaises(FileNotFoundError):
                interface.open_video_file(Path(tmp) / "missing.mp4")

    def test_stub_callbacks_clearly_marked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vdir = root / "videos"
            vdir.mkdir()
            (vdir / "video_001.mp4").write_bytes(b"a")
            query = root / "query.mp4"
            query.write_bytes(b"q")

            stub_build, stub_search = interface.make_stub_callbacks()
            meta = stub_build(str(vdir))
            self.assertTrue(meta["stub_mode"])
            self.assertEqual(meta["video_count"], 1)

            res = stub_search(str(query), str(vdir), top_k=5, use_index=True)
            self.assertEqual(len(res), 1)
            self.assertEqual(res[0]["video_id"], "video_001.mp4")


class InterfaceGuiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Không khởi tạo được Tk display: {exc}")
        self.root.withdraw()
        self.errors = []
        self.apps = []

    def tearDown(self):
        for app in self.apps:
            app.close()
        if hasattr(self, "root"):
            self.root.destroy()

    def test_build_and_search_worker_updates_table_and_unlocks_buttons(self):
        calls = []

        def fake_build(video_dir):
            calls.append(("build", video_dir))
            return {"video_count": 3, "cluster_count": 2, "schema_version": 1}

        def fake_search(query_path, video_dir, top_k=5, use_index=True):
            calls.append(("search", query_path, video_dir, top_k, use_index))
            return [
                {
                    "video_id": "video_002.mp4",
                    "score": 0.95,
                    "start_time": 4.0,
                    "end_time": 9.5,
                    "cost": 0.0526,
                }
            ]

        app = interface.VideoRetrievalApp(
            self.root,
            build_index=fake_build,
            search=fake_search,
            error_handler=lambda title, msg: self.errors.append((title, msg)),
        )
        self.apps.append(app)
        self.assertFalse(app.is_stub_mode)

        app.video_dir_var.set("database/videos")
        app.query_path_var.set("data/queries/q1.mp4")
        app.use_index_var.set(False)
        app.top_k_var.set(3)

        app.start_build_index()
        self.assertEqual(str(app.build_btn.cget("state")), "disabled")
        self.assertTrue(_pump_until(self.root, lambda: not app._busy))
        self.assertEqual(str(app.build_btn.cget("state")), "normal")
        self.assertIn("3 video, 2 cụm", app.status_var.get())

        app.start_search()
        self.assertEqual(str(app.search_btn.cget("state")), "disabled")
        self.assertTrue(_pump_until(self.root, lambda: not app._busy))
        self.assertEqual(str(app.search_btn.cget("state")), "normal")
        self.assertEqual(len(app.tree.get_children()), 1)
        first_item = app.tree.item(app.tree.get_children()[0], "values")
        self.assertEqual(first_item[1], "video_002.mp4")
        self.assertEqual(first_item[3], "4.00")
        self.assertEqual(first_item[4], "9.50")
        self.assertEqual(
            calls,
            [
                ("build", "database/videos"),
                ("search", "data/queries/q1.mp4", "database/videos", 3, False),
            ],
        )
        self.assertEqual(self.errors, [])

    def test_worker_error_and_stub_mode_banner(self):
        def failing_search(*_args, **_kwargs):
            raise RuntimeError("Video lỗi")

        app = interface.VideoRetrievalApp(
            self.root,
            build_index=lambda _d: {"video_count": 0, "cluster_count": 0},
            search=failing_search,
            error_handler=lambda title, msg: self.errors.append((title, msg)),
        )
        self.apps.append(app)
        app.video_dir_var.set("database/videos")
        app.query_path_var.set("data/queries/q1.mp4")
        app.start_search()
        self.assertTrue(_pump_until(self.root, lambda: not app._busy))
        self.assertEqual(self.errors, [("Lỗi VideoRetrieval", "Video lỗi")])
        self.assertEqual(str(app.search_btn.cget("state")), "normal")

        stub_app = interface.VideoRetrievalApp(
            self.root,
            error_handler=lambda title, msg: self.errors.append((title, msg)),
        )
        self.apps.append(stub_app)
        self.assertTrue(stub_app.is_stub_mode)
        self.assertIn("STUB", stub_app.mode_label.cget("text"))


if __name__ == "__main__":
    unittest.main()
