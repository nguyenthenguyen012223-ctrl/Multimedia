"""Giao diện Tkinter/ttk tìm kiếm và định vị đoạn video tương tự."""

import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import config

_DEFAULT_ROOT = Path(__file__).resolve().parent
_DEFAULT_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}


def _config_root():
    return Path(getattr(config, "ROOT", _DEFAULT_ROOT))


def _default_video_dir():
    return Path(getattr(config, "VIDEO_DIR", _config_root() / "database" / "videos"))


def _default_top_k():
    return int(getattr(config, "TOP_K", 5))


def _video_extensions():
    return set(getattr(config, "VIDEO_EXTENSIONS", _DEFAULT_EXTENSIONS))


def resolve_path(path_str, base_dir=None):
    """Chuẩn hóa đường dẫn tương đối theo thư mục gốc dự án."""
    raw = Path(str(path_str).strip())
    if raw.is_absolute():
        return raw
    root = Path(base_dir) if base_dir is not None else _config_root()
    return (root / raw).resolve()


def resolve_video_path(video_dir, video_id, base_dir=None):
    """Tìm đường dẫn đầy đủ tới video nguồn và bảo đảm nằm trong kho đã chọn."""
    name = str(video_id).strip()
    if not name:
        raise ValueError("Tên video không hợp lệ.")
    dir_path = resolve_path(video_dir, base_dir=base_dir).resolve()
    candidate = (dir_path / name).resolve()
    if candidate == dir_path or not candidate.is_relative_to(dir_path):
        raise ValueError("Video nằm ngoài kho đã tìm.")
    return candidate


def open_video_file(path):
    """Mở tệp video hợp lệ bằng trình phát mặc định của hệ điều hành (không shell=True)."""
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp video: {target}")
    if target.suffix.lower() not in _video_extensions():
        raise ValueError(f"Định dạng video không được hỗ trợ: {target.suffix or '(không có)'}")
    if sys.platform.startswith("win"):
        os.startfile(str(target))
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(target)])
    else:
        subprocess.Popen(["xdg-open", str(target)])
    return target


def format_results_for_table(results):
    """Chuyển danh sách kết quả schema 1.3 thành các dòng hiển thị cho bảng Top 5."""
    if results is None:
        return []
    if not isinstance(results, list):
        raise ValueError("Kết quả tìm kiếm phải là danh sách dict.")

    rows = []
    for rank, item in enumerate(results, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Phần tử kết quả thứ {rank} phải là dict.")
        for field in ("video_id", "score", "start_time", "end_time"):
            if field not in item:
                raise ValueError(f"Kết quả thứ {rank} thiếu trường '{field}'.")
        cost_val = item.get("cost")
        cost_str = f"{float(cost_val):.4f}" if isinstance(cost_val, (int, float)) else "-"
        rows.append(
            {
                "rank": rank,
                "video_id": str(item["video_id"]),
                "score": f"{float(item['score']):.4f}",
                "start_time": f"{float(item['start_time']):.2f}",
                "end_time": f"{float(item['end_time']):.2f}",
                "cost": cost_str,
                "raw": dict(item),
            }
        )
    return rows


def make_stub_callbacks():
    """Tạo callback giả lập cho chế độ test UI khi chưa nối backend."""
    extensions = _video_extensions()

    def _list_videos(video_dir):
        directory = resolve_path(video_dir)
        if not directory.is_dir():
            raise ValueError(f"Không tìm thấy thư mục video: {directory}")
        videos = sorted(
            p.name for p in directory.iterdir()
            if p.is_file() and p.suffix.lower() in extensions
        )
        if not videos:
            raise ValueError(f"Thư mục không có video hợp lệ: {directory}")
        return videos

    def stub_build_index(video_dir):
        videos = _list_videos(video_dir)
        return {
            "video_count": len(videos),
            "cluster_count": min(8, len(videos)),
            "schema_version": getattr(config, "SCHEMA_VERSION", 1),
            "stub_mode": True,
        }

    def stub_search(query_path, video_dir, top_k=5, use_index=True, *, mode="original"):
        query = resolve_path(query_path)
        if not query.is_file():
            raise ValueError(f"Không tìm thấy video truy vấn: {query}")
        videos = _list_videos(video_dir)
        limit = max(1, min(int(top_k), _default_top_k()))
        results = []
        for idx, name in enumerate(videos[:limit]):
            cost = round(0.1 * (idx + 1), 4)
            results.append(
                {
                    "video_id": name,
                    "score": round(1.0 / (1.0 + cost), 4),
                    "start_time": float(idx * 2),
                    "end_time": float(idx * 2 + 5),
                    "cost": cost,
                }
            )
        return results

    return stub_build_index, stub_search


class VideoRetrievalApp:
    """Ứng dụng Tkinter/ttk cho phép lập chỉ mục và tìm kiếm đoạn video."""

    def __init__(
        self,
        root,
        build_index=None,
        search=None,
        error_handler=None,
    ):
        self.root = root
        self.is_stub_mode = build_index is None or search is None
        stub_build, stub_search = make_stub_callbacks()
        self.build_index_cb = build_index if build_index is not None else stub_build
        self.search_cb = search if search is not None else stub_search
        self.error_handler = error_handler or messagebox.showerror

        self.task_queue = queue.Queue()
        self._busy = False
        self._request_seq = 0
        self._active_request_id = None
        self._poll_job = None
        self._row_data = {}
        self._result_dir = None
        self._result_query = None

        self.video_dir_var = tk.StringVar(value=str(_default_video_dir()))
        self.query_path_var = tk.StringVar(value="")
        self.use_index_var = tk.BooleanVar(value=True)
        self.search_mode = tk.StringVar(value="original")
        self.top_k_var = tk.IntVar(value=_default_top_k())
        self.status_var = tk.StringVar(value="Sẵn sàng.")
        self.hint_var = tk.StringVar(
            value="Chọn dòng kết quả để xem mốc thời gian hoặc nhấn đúp để mở video."
        )

        self._build_widgets()
        self._schedule_poll()

    def _build_widgets(self):
        self.root.title("VideoRetrieval — Tìm video gốc và video tương tự")
        self.root.minsize(780, 480)

        container = ttk.Frame(self.root, padding=12)
        container.pack(fill=tk.BOTH, expand=True)

        mode_text = (
            "CHẾ ĐỘ TEST (STUB): Backend chưa kết nối — kết quả chỉ minh họa giao diện."
            if self.is_stub_mode
            else "Chế độ: Đã kết nối backend VideoRetrieval."
        )
        mode_fg = "#9a3412" if self.is_stub_mode else "#166534"
        self.mode_label = tk.Label(
            container,
            text=mode_text,
            fg=mode_fg,
            anchor="w",
            font=("TkDefaultFont", 9, "bold"),
        )
        self.mode_label.pack(fill=tk.X, pady=(0, 8))

        input_frame = ttk.LabelFrame(container, text="Dữ liệu đầu vào", padding=10)
        input_frame.pack(fill=tk.X, pady=(0, 8))
        input_frame.columnconfigure(1, weight=1)

        ttk.Label(input_frame, text="Thư mục video nguồn:").grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        self.video_dir_entry = ttk.Entry(input_frame, textvariable=self.video_dir_var)
        self.video_dir_entry.grid(row=0, column=1, sticky="ew", pady=4)
        self.browse_dir_btn = ttk.Button(
            input_frame, text="Chọn thư mục...", command=self._browse_video_dir
        )
        self.browse_dir_btn.grid(row=0, column=2, padx=(8, 0), pady=4)

        ttk.Label(input_frame, text="Video truy vấn:").grid(
            row=1, column=0, sticky="w", padx=(0, 8), pady=4
        )
        self.query_entry = ttk.Entry(input_frame, textvariable=self.query_path_var)
        self.query_entry.grid(row=1, column=1, sticky="ew", pady=4)
        self.browse_query_btn = ttk.Button(
            input_frame, text="Chọn video...", command=self._browse_query_video
        )
        self.browse_query_btn.grid(row=1, column=2, padx=(8, 0), pady=4)

        modes = ttk.Frame(input_frame)
        modes.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(6, 0))
        ttk.Label(modes, text="Chế độ tìm kiếm").pack(side=tk.LEFT)
        self.mode_buttons = []
        for key, label, score in (
            ("original", "Tìm video gốc", getattr(config, "MIN_MATCH_SCORE", 0.88)),
            ("similar", "Tìm video tương tự", getattr(config, "MIN_SIMILAR_SCORE", 0.70)),
        ):
            button = ttk.Radiobutton(modes, variable=self.search_mode, value=key,
                                     text=f"{label} (≥ {score:.2f})".replace(".", ","),
                                     command=self._mode_changed)
            button.pack(side=tk.LEFT, padx=(18, 0))
            self.mode_buttons.append(button)

        options_frame = ttk.Frame(input_frame)
        options_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(6, 0))

        self.use_index_chk = ttk.Checkbutton(
            options_frame,
            text="Dùng chỉ mục K-Means (use_index)",
            variable=self.use_index_var,
        )
        self.use_index_chk.pack(side=tk.LEFT)

        ttk.Label(options_frame, text="Top K:").pack(side=tk.LEFT, padx=(18, 6))
        self.top_k_spin = ttk.Spinbox(
            options_frame,
            from_=1,
            to=_default_top_k(),
            width=4,
            textvariable=self.top_k_var,
        )
        self.top_k_spin.pack(side=tk.LEFT)

        action_frame = ttk.Frame(container)
        action_frame.pack(fill=tk.X, pady=(0, 8))

        self.build_btn = ttk.Button(
            action_frame, text="Lập chỉ mục", command=self.start_build_index
        )
        self.build_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.search_btn = ttk.Button(
            action_frame, text="Tìm kiếm", command=self.start_search
        )
        self.search_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.open_result_btn = ttk.Button(
            action_frame, text="Mở video kết quả", command=self.open_selected_result, state="disabled"
        )
        self.open_result_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.open_query_btn = ttk.Button(
            action_frame, text="Mở video truy vấn", command=self.open_query_video
        )
        self.open_query_btn.pack(side=tk.LEFT)
        self.compare_btn = ttk.Button(
            action_frame, text="So sánh song song", state="disabled",
            command=lambda: self.open_selected_result(compare=True)
        )
        self.compare_btn.pack(side=tk.LEFT, padx=8)

        table_frame = ttk.LabelFrame(container, text="Kết quả Top 5", padding=8)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        columns = ("rank", "video_id", "score", "start_time", "end_time", "cost")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse", height=8
        )
        headers = {
            "rank": ("Hạng", 60, "center"),
            "video_id": ("Video nguồn", 220, "w"),
            "score": ("Điểm (Score)", 110, "e"),
            "start_time": ("Bắt đầu (s)", 110, "e"),
            "end_time": ("Kết thúc (s)", 110, "e"),
            "cost": ("Chi phí (Cost)", 110, "e"),
        }
        for col, (title, width, anchor) in headers.items():
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor=anchor)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<<TreeviewSelect>>", self._on_select_row)
        self.tree.bind("<Double-1>", lambda _event: self.open_selected_result())

        footer = ttk.Frame(container)
        footer.pack(fill=tk.X)
        ttk.Label(footer, textvariable=self.status_var, anchor="w").pack(fill=tk.X)
        ttk.Label(footer, textvariable=self.hint_var, anchor="w").pack(
            fill=tk.X, pady=(2, 0)
        )

    def _browse_video_dir(self):
        selected = filedialog.askdirectory(initialdir=self.video_dir_var.get() or str(_config_root()))
        if selected:
            self.video_dir_var.set(selected)

    def _browse_query_video(self):
        selected = filedialog.askopenfilename(
            title="Chọn video truy vấn",
            filetypes=[
                ("Video files", "*.mp4 *.avi *.mov *.mkv"),
                ("All files", "*.*"),
            ],
        )
        if selected:
            self.query_path_var.set(selected)

    def _mode_changed(self):
        self._result_dir = None
        self._result_query = None
        self.populate_results([])
        self.status_var.set("Nhấn Tìm kiếm để chạy với chế độ đã chọn.")
        self.hint_var.set("So sánh màu sắc, kết cấu và bố cục. Kết quả có thể khác nguồn."
                          if self.search_mode.get() == "similar"
                          else "Dùng một đoạn cắt để xác định video gốc trong kho.")

    def _set_busy(self, busy, status_text=None):
        self._busy = busy
        state = "disabled" if busy else "normal"
        for widget in (
            *self.mode_buttons,
            self.build_btn,
            self.search_btn,
            self.browse_dir_btn,
            self.browse_query_btn,
            self.video_dir_entry,
            self.query_entry,
            self.use_index_chk,
            self.top_k_spin,
            self.open_query_btn,
        ):
            widget.configure(state=state)
        result_state = "disabled" if busy or not self._row_data else "normal"
        self.open_result_btn.configure(state=result_state)
        self.compare_btn.configure(state=result_state)
        if status_text is not None:
            self.status_var.set(status_text)

    def _schedule_poll(self):
        try:
            self._poll_job = self.root.after(50, self._poll_queue)
        except tk.TclError:
            self._poll_job = None

    def _poll_queue(self):
        try:
            while True:
                kind, payload = self.task_queue.get_nowait()
                if kind == "build_done":
                    request_id, metadata = payload
                    if request_id == self._active_request_id:
                        self._active_request_id = None
                        self._handle_build_done(metadata)
                elif kind == "search_done":
                    request_id, search_dir, search_query, use_index, mode, results = payload
                    if request_id == self._active_request_id:
                        self._active_request_id = None
                        self._handle_search_done(
                            results,
                            search_dir=search_dir,
                            search_query=search_query,
                            use_index=use_index,
                            mode=mode,
                        )
                elif kind == "worker_error":
                    request_id, message = payload
                    if request_id == self._active_request_id:
                        self._active_request_id = None
                        self._handle_worker_error(message)
                elif kind == "error":
                    self._active_request_id = None
                    self._handle_worker_error(payload)
        except queue.Empty:
            pass
        finally:
            if self.root.winfo_exists():
                self._schedule_poll()

    def _handle_build_done(self, metadata):
        self._set_busy(False)
        prefix = "[TEST STUB] " if self.is_stub_mode else ""
        if isinstance(metadata, dict):
            videos = metadata.get("video_count", "?")
            clusters = metadata.get("cluster_count", "?")
            self.status_var.set(
                f"{prefix}Lập chỉ mục xong: {videos} video, {clusters} cụm."
            )
        else:
            self.status_var.set(f"{prefix}Lập chỉ mục hoàn tất.")

    def _handle_search_done(
        self,
        results,
        *,
        search_dir=None,
        search_query=None,
        use_index=None,
        mode=None,
    ):
        self._result_dir = search_dir if search_dir is not None else getattr(self, "_search_dir", None)
        self._result_query = search_query if search_query is not None else getattr(self, "_search_query", None)
        indexed = use_index if use_index is not None else getattr(self, "_indexed_search", True)
        active_mode = mode if mode is not None else self.search_mode.get()
        self.populate_results(results)
        self._set_busy(False)
        prefix = "[TEST STUB] " if self.is_stub_mode else ""
        if not results:
            self.status_var.set(prefix + "Không tìm thấy video phù hợp.")
            if active_mode == "original":
                self.hint_var.set("Muốn xem cảnh gần giống? Chọn Tìm video tương tự rồi nhấn Tìm kiếm.")
            else:
                self.hint_var.set("Thử bỏ chọn K-Means để quét toàn bộ kho."
                                  if indexed else "Đã quét toàn bộ kho. Hãy thử một đoạn khác.")
        else:
            self.status_var.set(f"{prefix}Tìm thấy {len(self._row_data)} kết quả. Chọn So sánh song song để đối chiếu.")

    def _show_alert(self, message):
        """Hiển thị cảnh báo UI/xem trước mà không mở khóa worker đang chạy."""
        if not self._busy:
            self.status_var.set(f"Lỗi: {message}")
        self.error_handler("Lỗi VideoRetrieval", message)

    def _handle_worker_error(self, message):
        self._set_busy(False, f"Lỗi: {message}")
        self.error_handler("Lỗi VideoRetrieval", message)

    def _handle_error(self, message):
        self._handle_worker_error(message)

    def populate_results(self, results):
        """Nạp danh sách kết quả vào bảng Treeview."""
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)
        self._row_data.clear()

        formatted = format_results_for_table(results)
        self.compare_btn.configure(state="normal" if formatted else "disabled")
        self.open_result_btn.configure(state="normal" if formatted else "disabled")
        for row in formatted:
            item_id = self.tree.insert(
                "",
                tk.END,
                values=(
                    row["rank"],
                    row["video_id"],
                    row["score"],
                    row["start_time"],
                    row["end_time"],
                    row["cost"],
                ),
            )
            self._row_data[item_id] = row["raw"]
        if formatted:
            first_id = self.tree.get_children()[0]
            self.tree.selection_set(first_id)
            self._update_hint_for_row(self._row_data[first_id])
        else:
            self.hint_var.set("Không có kết quả phù hợp.")

    def _update_hint_for_row(self, row):
        self.hint_var.set(
            f"Video: {row['video_id']} | Mốc khớp: "
            f"{float(row['start_time']):.2f}s – {float(row['end_time']):.2f}s "
            "• Nhấn đúp để xem từ mốc khớp."
        )

    def _on_select_row(self, _event=None):
        selected = self.tree.selection()
        if not selected:
            return
        row = self._row_data.get(selected[0])
        if row is not None:
            self._update_hint_for_row(row)

    def start_build_index(self):
        """Chạy build_index trên worker thread."""
        if self._busy:
            return
        video_dir = self.video_dir_var.get().strip()
        if not video_dir:
            self._show_alert("Vui lòng chọn thư mục video nguồn.")
            return

        self._request_seq += 1
        request_id = self._request_seq
        self._active_request_id = request_id
        self._set_busy(True, "Đang lập chỉ mục K-Means...")

        def worker():
            try:
                result = self.build_index_cb(video_dir)
                self.task_queue.put(("build_done", (request_id, result)))
            except Exception as exc:
                self.task_queue.put(("worker_error", (request_id, str(exc))))

        threading.Thread(target=worker, daemon=True).start()

    def start_search(self):
        """Chạy search trên worker thread."""
        if self._busy:
            return
        query_path = self.query_path_var.get().strip()
        video_dir = self.video_dir_var.get().strip()
        if not query_path:
            self._show_alert("Vui lòng chọn video truy vấn.")
            return
        if not video_dir:
            self._show_alert("Vui lòng chọn thư mục video nguồn.")
            return
        try:
            top_k = int(self.top_k_var.get())
            if top_k < 1:
                raise ValueError
        except (tk.TclError, ValueError):
            self._show_alert("Top K phải là số nguyên dương.")
            return

        use_index = bool(self.use_index_var.get())
        mode = self.search_mode.get()
        search_dir = resolve_path(video_dir)
        search_query = resolve_path(query_path)
        self._result_dir = None
        self._result_query = None
        self._search_dir = search_dir
        self._search_query = search_query
        self._indexed_search = use_index
        options = {"mode": "similar"} if mode == "similar" else {}
        self.populate_results([])
        self.hint_var.set("")
        self._request_seq += 1
        request_id = self._request_seq
        self._active_request_id = request_id
        self._set_busy(True, "Đang trích xuất đặc trưng và tìm kiếm...")

        def worker():
            try:
                results = self.search_cb(
                    query_path,
                    video_dir,
                    top_k=top_k,
                    use_index=use_index,
                    **options,
                )
                self.task_queue.put(
                    ("search_done", (request_id, search_dir, search_query, use_index, mode, results))
                )
            except Exception as exc:
                self.task_queue.put(("worker_error", (request_id, str(exc))))

        threading.Thread(target=worker, daemon=True).start()

    def open_selected_result(self, compare=False):
        """Mở video nguồn của dòng đang chọn trong bảng kết quả."""
        selected = self.tree.selection()
        if not selected:
            self._show_alert("Vui lòng chọn một kết quả trong bảng.")
            return
        row = self._row_data.get(selected[0])
        if row is None:
            return
        try:
            folder = self._result_dir or resolve_path(self.video_dir_var.get())
            path = resolve_video_path(folder, row["video_id"])
            if path.suffix.lower() not in _video_extensions():
                raise ValueError(f"Không tìm thấy video hợp lệ: {path}")
            if compare:
                from video_player import Player
                if (
                    not path.is_file()
                    or self._result_query is None
                    or not self._result_query.is_file()
                    or self._result_query.suffix.lower() not in _video_extensions()
                ):
                    raise ValueError("Video đã di chuyển hoặc không hợp lệ. Hãy tìm kiếm lại.")
                Player(self.root, self._result_query, open_video_file,
                       compare=(path, row["start_time"], row["end_time"]))
            else:
                self._preview(path, row["start_time"], row["end_time"])
            self._update_hint_for_row(row)
        except Exception as exc:
            self._show_alert(str(exc))

    def open_query_video(self):
        """Xem và tua video truy vấn."""
        query_str = self.query_path_var.get().strip()
        if not query_str:
            self._show_alert("Chưa chọn video truy vấn.")
            return
        try:
            self._preview(resolve_path(query_str))
        except Exception as exc:
            self._show_alert(str(exc))

    def _preview(self, path, start=0.0, end=None):
        from video_player import Player

        if not path.is_file() or path.suffix.lower() not in _video_extensions():
            raise ValueError(f"Không tìm thấy video hợp lệ: {path}")
        return Player(self.root, path, open_video_file, start, end)

    def close(self):
        """Hủy lịch đọc queue khi đóng cửa sổ."""
        if self._poll_job is not None:
            try:
                self.root.after_cancel(self._poll_job)
            except tk.TclError:
                pass
            self._poll_job = None


def run_gui(build_index=None, search=None):
    """Khởi chạy cửa sổ GUI chính với hai callback build_index và search."""
    root = tk.Tk()
    app = VideoRetrievalApp(root, build_index=build_index, search=search)

    def on_close():
        app.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    run_gui()
