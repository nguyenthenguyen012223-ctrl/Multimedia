"""Seekable Tk preview. The decoder runs on a single worker, never on Tk."""
import math
import time
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor
from tkinter import ttk

import cv2


def clock(seconds):
    minutes, tenths = divmod(round(seconds * 10), 600)
    return f"{minutes:02d}:{tenths / 10:04.1f}"


def preview(frame, max_width=800):
    """Sample BGR pixels and pack RGB bytes for Tk's PPM decoder."""
    height, width, _ = frame.shape
    step = max(1, math.ceil(width / max_width), math.ceil(height / 450))
    small = frame[::step, ::step]
    h, w, _ = small.shape
    bgr = small.tobytes()
    rgb = bytearray(len(bgr))
    rgb[0::3], rgb[1::3], rgb[2::3] = bgr[2::3], bgr[1::3], bgr[0::3]
    return f"P6\n{w} {h}\n255\n".encode() + rgb


class Decoder:
    cap = None
    max_width = 800

    def open(self, path):
        self.cap = cv2.VideoCapture(str(path))
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not self.cap.isOpened() or not math.isfinite(fps) or fps <= 0 or count < 1:
            raise ValueError("Không đọc được video. Hãy thử mở bằng trình phát ngoài.")
        self.next_frame = 0
        return fps, count

    def read(self, index):
        if not 0 <= index - self.next_frame <= 10:
            if not self.cap.set(cv2.CAP_PROP_POS_FRAMES, index):
                raise ValueError("Không thể tua video này.")
        else:
            for _ in range(index - self.next_frame):
                if not self.cap.grab():
                    raise ValueError("Không đọc được khung hình.")
        ok, frame = self.cap.read()
        if not ok:
            raise ValueError("Không đọc được khung hình.")
        self.next_frame = index + 1
        return preview(frame, self.max_width)

    def close(self):
        if self.cap is not None:
            self.cap.release()


class PairDecoder:
    """Map the query timeline linearly onto the selected half-open source interval."""
    def __init__(self, source, start, end):
        self.source, self.start, self.end = source, start, end
        self.left, self.right = Decoder(), Decoder()
        self.left.max_width = self.right.max_width = 490
        self.last_index = None

    def open(self, path):
        fps, self.count = self.left.open(path)
        self.source_fps, total = self.right.open(self.source)
        self.last = min(total-1, math.ceil(self.end*self.source_fps-1e-8)-1)
        return fps, self.count

    def read(self, index):
        t = self.start + (self.end-self.start) * index/self.count
        target = min(self.last, round(t*self.source_fps))
        if self.last_index != target:
            self.cached = self.right.read(target)
            self.last_index = target
        return self.left.read(index), self.cached, target/self.source_fps

    def close(self):
        self.left.close()
        self.right.close()


class Player(tk.Toplevel):
    def __init__(self, parent, path, external, start=0.0, end=None, *, compare=None):
        super().__init__(parent)
        self.caption = f"Xem video • {path.name}"
        self.title(self.caption)
        self.minsize(580, 350)
        self.geometry("820x570")
        self.start = float(start)
        self.fps = None
        self.playing = True
        self.dragging = False
        self.current = -1
        self.pending = None
        self.requested = None
        self.compare = compare
        panel = tk.Frame(self, bg="#101820")
        panel.pack(fill="both", expand=True)
        panel.rowconfigure(1, weight=1)
        panel.columnconfigure(0, weight=1, uniform="video")
        self.image = tk.Label(panel, bg="#101820", fg="white", text="Đang mở video…")
        self.image.grid(row=1, column=0, sticky="nsew")
        if compare:
            src, begin, finish = compare
            self.caption = "So sánh video • Tua đồng thời"
            self.title(self.caption)
            self.geometry("1020x580")
            panel.columnconfigure(1, weight=1, uniform="video")
            ttk.Label(panel, text=f"Truy vấn • {path.name}", anchor="center").grid(
                row=0, column=0, sticky="ew", ipady=5)
            self.source_label = ttk.Label(panel, text=src.name, anchor="center")
            self.source_label.grid(row=0, column=1, sticky="ew", ipady=5)
            self.other = tk.Label(panel, bg="#101820", fg="white", text="Đang mở đoạn khớp…")
            self.other.grid(row=1, column=1, sticky="nsew", padx=(2,0))
            self.other.bind("<Button-1>", self.toggle)
        self.bar = tk.Canvas(self, height=32, highlightthickness=0, cursor="hand2")
        self.bar.pack(fill="x", padx=12)
        self.bar.bind("<Button-1>", self.drag)
        self.bar.bind("<B1-Motion>", self.drag)
        self.bar.bind("<ButtonRelease-1>", self.release)
        self.bar.bind("<Configure>", lambda e: self.draw())
        self.end = end
        controls = ttk.Frame(self)
        controls.pack(fill="x", padx=12)
        self.button = ttk.Button(controls, text="Tạm dừng", command=self.toggle)
        self.button.pack(side="left")
        for offset in (-5, 5):
            ttk.Button(controls, text=f"{offset:+d} giây", width=9,
                       command=lambda d=offset: self.skip(d)).pack(side="left", padx=2)
        if end is not None:
            ttk.Button(controls, text="Về đoạn khớp",
                       command=lambda: self.seek(self.start)).pack(side="left")
        self.timer = ttk.Label(controls)
        self.timer.pack(side="left", padx=10)
        if compare:
            ttk.Button(controls, text="Xem lại", command=self.replay).pack(side="right")
        else:
            ttk.Button(controls, text="Mở ngoài", command=lambda: external(path)).pack(side="right")
        hint = "Kéo thanh để tua  •  Phím cách để phát/dừng  •  Xem trước không tiếng"
        if end is not None:
            hint = f"Đoạn khớp {start:.2f}–{end:.2f} giây   |   " + hint
        if compare:
            hint = f"Nguồn {begin:.2f}–{finish:.2f} giây • Đồng bộ theo tỷ lệ thời lượng • Kéo thanh để tua cả hai"
        ttk.Label(self, text=hint).pack(pady=6)
        self.image.bind("<Button-1>", self.toggle)
        self.bind("<Left>", lambda e: self.skip(-5))
        self.bind("<Right>", lambda e: self.skip(5))
        self.bind("<space>", self.toggle)
        for child in controls.winfo_children():
            child.bind("<space>", self.toggle)
        self.bind("<Escape>", lambda e: self.destroy())
        self.decoder = PairDecoder(*compare) if compare else Decoder()
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.job = self.pool.submit(self.decoder.open, path)
        self.bind("<Destroy>", self.cleanup)
        self.tick_id = self.after(10, self.tick)
        self.focus_set()

    def cleanup(self, event):
        if event.widget is self:
            self.after_cancel(self.tick_id)
            self.pool.submit(self.decoder.close)
            self.pool.shutdown(wait=False)

    def draw(self):
        if not self.fps:
            return
        width = max(1, self.bar.winfo_width() - 20)
        x = 10 + self.position / self.duration * width
        self.bar.delete("all")
        self.bar.create_line(10, 16, 10+width, 16, width=6, fill="#bbc6cf")
        self.bar.create_line(10, 16, x, 16, width=6, fill="#087a89")
        if self.end is not None:
            self.bar.create_line(10+width*self.start/self.duration, 24,
                                 10+width*self.end/self.duration, 24, width=4, fill="#c57405")
        self.bar.create_oval(x-7, 9, x+7, 23, fill="#087a89", outline="")
        self.timer.configure(text=f"{clock(self.position)} / {clock(self.duration)}")

    def drag(self, event):
        if self.fps:
            self.dragging = True
            self.position = self.duration * min(1, max(0, (event.x-10)/max(1,self.bar.winfo_width()-20)))
            self.draw()

    def release(self, event):
        if self.dragging:
            self.drag(event)
            self.dragging = False
            self.seek(self.position)

    def seek(self, seconds):
        if self.fps:
            self.image.configure(cursor="watch")
            self.title(self.caption + " • Đang tua…")
            self.position = min(self.duration, max(0, seconds))
            self.pending = min(self.count-1, round(self.position*self.fps))
            self.draw()

    def skip(self, delta):
        if self.fps:
            self.seek(self.position+delta)
        return "break"

    def replay(self):
        self.seek(0)
        if not self.playing:
            self.toggle()

    def toggle(self, event=None):
        if self.fps:
            self.playing = not self.playing
            if self.playing:
                if self.current == self.count-1 and self.pending is None:
                    self.seek(0)
                self.origin = time.monotonic()-self.position
            self.button.configure(text="Tạm dừng" if self.playing else "Phát")
        return "break"

    def tick(self):
        if self.job is not None and self.job.done():
            try:
                result = self.job.result()
            except Exception as exc:
                self.image.configure(cursor="")
                self.title(self.caption)
                self.image.configure(image="", text=str(exc))
                if self.compare:
                    self.other.configure(image="", text="Không thể so sánh")
                self.button.state(["disabled"])
                self.fps = None
                return
            self.job = None
            if self.fps is None:
                self.fps, self.count = result
                self.duration = self.count/self.fps
                self.seek(self.start)
            elif self.pending is None and not self.dragging:
                if self.seeking:
                    self.image.configure(cursor="")
                    self.title(self.caption)
                if self.compare:
                    result, right, timestamp = result
                    self.right_photo = tk.PhotoImage(master=self, data=right, format="PPM")
                    self.other.configure(image=self.right_photo, text="")
                    self.source_label.configure(text=f"{self.compare[0].name} • {timestamp:.2f} giây")
                self.photo = tk.PhotoImage(master=self, data=result, format="PPM")
                self.image.configure(image=self.photo, text="")
                self.current = self.requested
                self.position = self.current/self.fps
                if self.seeking:
                    self.origin = time.monotonic()-self.position
                if self.current == self.count-1:
                    self.position = self.duration
                    self.playing = False
                    self.button.configure(text="Phát")
                self.draw()
        if self.job is None and not self.dragging:
            self.seeking = self.pending is not None
            if self.seeking:
                target, self.pending = self.pending, None
            elif self.playing:
                target = min(self.count-1, int((time.monotonic()-self.origin)*self.fps))
            else:
                target = self.current
            if self.seeking or target > self.current:
                self.requested = target
                self.job = self.pool.submit(self.decoder.read, target)
        self.tick_id = self.after(12, self.tick)
