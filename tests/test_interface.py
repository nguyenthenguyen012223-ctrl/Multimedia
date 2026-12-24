"""Kiểm thử đơn vị cho interface.py (bảng kết quả, callback, thread + queue, mở video)."""

import tempfile
import threading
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

            non_video = Path(tmp) / "notes.txt"
            non_video.write_text("not a video", encoding="utf-8")
            with patch("interface.os.startfile", create=True) as mock_start, patch(
                "interface.subprocess.Popen"
            ) as mock_popen:
                with self.assertRaises(ValueError):
                    interface.open_video_file(non_video)
                mock_start.assert_not_called()
                mock_popen.assert_not_called()

    def test_resolve_video_path_rejects_outside_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            outside = root / "outside.mp4"
            outside.write_bytes(b"out")

            inside = repo / "clip.mp4"
            inside.write_bytes(b"in")
            self.assertEqual(interface.resolve_video_path(repo, "clip.mp4"), inside.resolve())

            for bad_id in ("../outside.mp4", str(outside), ""):
                with self.subTest(bad_id=bad_id), self.assertRaises(ValueError):
                    interface.resolve_video_path(repo, bad_id)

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

    def test_open_result_uses_searched_folder_and_rejects_invalid_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo_a = root / "repo_a"
            repo_b = root / "repo_b"
            repo_a.mkdir()
            repo_b.mkdir()
            clip_a = repo_a / "same.mp4"
            clip_b = repo_b / "same.mp4"
            clip_a.write_bytes(b"a")
            clip_b.write_bytes(b"b")
            outside = root / "outside.mp4"
            outside.write_bytes(b"out")
            non_video = repo_a / "readme.txt"
            non_video.write_text("txt", encoding="utf-8")
            query = root / "query.mp4"
            query.write_bytes(b"q")

            def fake_search(query_path, video_dir, top_k=5, use_index=True):
                return [
                    {
                        "video_id": "same.mp4",
                        "score": 0.95,
                        "start_time": 1.0,
                        "end_time": 5.0,
                        "cost": 0.05,
                    }
                ]

            app = interface.VideoRetrievalApp(
                self.root,
                build_index=lambda _d: {"video_count": 1, "cluster_count": 1},
                search=fake_search,
                error_handler=lambda title, msg: self.errors.append((title, msg)),
            )
            self.apps.append(app)
            app.video_dir_var.set(str(repo_a))
            app.query_path_var.set(str(query))
            app.start_search()
            self.assertTrue(_pump_until(self.root, lambda: not app._busy))

            # Đổi thư mục sang kho B sau khi tìm ở kho A: mở kết quả cũ vẫn phải mở từ kho A.
            app.video_dir_var.set(str(repo_b))
            with patch("video_player.Player") as mock_player:
                app.open_selected_result()
                mock_player.assert_called_once()
                self.assertEqual(mock_player.call_args.args[1], clip_a.resolve())

            # Từ chối video nằm ngoài kho đã tìm hoặc tệp không phải video.
            selected = app.tree.selection()[0]
            app._row_data[selected]["video_id"] = "../outside.mp4"
            with patch("video_player.Player") as mock_player:
                app.open_selected_result()
                mock_player.assert_not_called()
            self.assertIn("ngoài kho", self.errors[-1][1])

            app._row_data[selected]["video_id"] = "readme.txt"
            with patch("video_player.Player") as mock_player:
                app.open_selected_result()
                mock_player.assert_not_called()
            self.assertIn("Không tìm thấy video hợp lệ", self.errors[-1][1])

            app.query_path_var.set(str(non_video))
            with patch("video_player.Player") as mock_player:
                app.open_query_video()
                mock_player.assert_not_called()
            self.assertIn("Không tìm thấy video hợp lệ", self.errors[-1][1])

    def test_preview_alert_does_not_unlock_active_search_or_mix_results(self):
        release_first = threading.Event()
        started = []

        def slow_search(query_path, video_dir, top_k=5, use_index=True):
            started.append(query_path)
            release_first.wait(timeout=2.0)
            return [
                {
                    "video_id": "video_005.mp4",
                    "score": 0.949,
                    "start_time": 9.5,
                    "end_time": 14.0,
                    "cost": 0.0537,
                }
            ]

        app = interface.VideoRetrievalApp(
            self.root,
            build_index=lambda _d: {"video_count": 1, "cluster_count": 1},
            search=slow_search,
            error_handler=lambda title, msg: self.errors.append((title, msg)),
        )
        self.apps.append(app)
        app.video_dir_var.set("database/videos")
        app.query_path_var.set("data/queries/query_005.mp4")

        app.start_search()
        self.assertTrue(app._busy)
        for widget in (
            app.build_btn,
            app.search_btn,
            app.video_dir_entry,
            app.query_entry,
            app.use_index_chk,
            app.top_k_spin,
            app.open_query_btn,
        ):
            self.assertEqual(str(widget.cget("state")), "disabled")

        # Gây cảnh báo xem trước khi lượt tìm vẫn đang chạy: không được mở khóa worker.
        app.query_path_var.set("")
        app.open_query_video()
        self.assertEqual(self.errors[-1], ("Lỗi VideoRetrieval", "Chưa chọn video truy vấn."))
        self.assertTrue(app._busy)
        self.assertEqual(str(app.search_btn.cget("state")), "disabled")

        # Thử bắt đầu lượt tìm thứ hai khi lượt đầu chưa xong: phải bị chặn.
        app.query_path_var.set("data/queries/query_002.mp4")
        app.start_search()
        self.assertEqual(started, ["data/queries/query_005.mp4"])

        # Gói tin cũ từ mã lượt khác phải bị bỏ qua.
        app.task_queue.put(
            (
                "search_done",
                (
                    0,
                    interface.resolve_path("database/videos"),
                    interface.resolve_path("data/queries/stale.mp4"),
                    True,
                    "original",
                    [
                        {
                            "video_id": "stale.mp4",
                            "score": 0.99,
                            "start_time": 0.0,
                            "end_time": 1.0,
                            "cost": 0.01,
                        }
                    ],
                ),
            )
        )
        app.task_queue.put(("worker_error", (0, "stale error")))
        self.root.update()
        self.assertTrue(app._busy)
        self.assertEqual(len(app.tree.get_children()), 0)

        release_first.set()
        self.assertTrue(_pump_until(self.root, lambda: not app._busy))
        self.assertEqual(app._result_query, interface.resolve_path("data/queries/query_005.mp4"))
        self.assertEqual(len(app.tree.get_children()), 1)
        first_item = app.tree.item(app.tree.get_children()[0], "values")
        self.assertEqual(first_item[1], "video_005.mp4")
        self.assertEqual(str(app.search_btn.cget("state")), "normal")
        self.assertEqual(str(app.open_query_btn.cget("state")), "normal")


if __name__ == "__main__":
    unittest.main()
