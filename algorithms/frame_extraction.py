
"""
Module trich xuat khung hinh video.

Thanh vien phu trach: Tan
Thuat toan: Frame Extraction
"""

import cv2
import math
from pathlib import Path


def _sample_pixels(frame, size):
    """Nearest neighbor on the decoded BGR buffer, without a full-frame list."""
    height, width, _ = frame.shape
    buf = memoryview(frame).cast("B")
    columns = [3 * (x * width // size) for x in range(size)]
    pixels = []
    for y in range(size):
        offset = (y * height // size) * width * 3
        pixels.append([list(buf[offset+x:offset+x+3]) for x in columns])
    return pixels


def extract_frames(path, sample_fps=2, *, output_size=None):
    """
    Trich xuat khung hinh theo tan suat lay mau.

    Tham so:
        path: Duong dan video.
        sample_fps: So frame lay mau moi giay.

    Tra ve iterator gom cac dictionary:
        frame_index: Chi so frame goc.
        timestamp: Thoi gian tinh bang giay.
        pixels: Ma tran pixel BGR dang list.
    """

    if output_size is not None and (type(output_size) is not int or output_size <= 0):
        raise ValueError("output_size phải là số nguyên dương")
    if not math.isfinite(sample_fps) or sample_fps <= 0:
        raise ValueError("sample_fps phai lon hon 0")

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Khong tim thay video: {path}"
        )

    capture = cv2.VideoCapture(str(path))

    try:

        if not capture.isOpened():
            raise ValueError(
                f"Khong the mo video: {path}"
            )

        fps = float(
            capture.get(cv2.CAP_PROP_FPS)
        )

        if not math.isfinite(fps) or fps <= 0:
            raise ValueError("FPS video khong hop le")

        frame_index = 0
        sample_index = 0
        target_index = 0

        while True:

            selected = fps <= sample_fps or frame_index == target_index
            if output_size is not None and not selected:
                if not capture.grab():
                    break
                frame_index += 1
                continue
            success, frame = capture.read()

            if not success:
                break

            if selected:

                yield {
                    "frame_index": frame_index,
                    "timestamp": frame_index / fps,
                    "pixels": (frame.tolist() if output_size is None
                               else _sample_pixels(frame, output_size))
                }

                if fps > sample_fps:

                    sample_index += 1

                    target_index = math.floor(
                        sample_index
                        * fps
                        / sample_fps
                        + 0.5
                    )

            frame_index += 1

        if frame_index == 0:
            raise ValueError(
                "Video khong co frame doc duoc"
            )

    finally:
        capture.release()
