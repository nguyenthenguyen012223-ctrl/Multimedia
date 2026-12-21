
"""
Module trich xuat khung hinh video.

Thanh vien phu trach: Tan
Thuat toan: Frame Extraction
"""

import cv2
import math
from pathlib import Path


def extract_frames(path, sample_fps=2):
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

            success, frame = capture.read()

            if not success:
                break

            if (
                fps <= sample_fps
                or frame_index == target_index
            ):

                yield {
                    "frame_index": frame_index,
                    "timestamp": frame_index / fps,
                    "pixels": frame.tolist()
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
