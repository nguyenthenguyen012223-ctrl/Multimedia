
import cv2
import math
from pathlib import Path


def video_metadata(path):
    """
    Đọc thông tin metadata của video.

    Kết quả gồm:
    - fps: số khung hình mỗi giây
    - frame_count: tổng số khung hình
    - width: chiều rộng
    - height: chiều cao
    - duration: thời lượng tính bằng giây
    """

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Không tìm thấy video: {path}"
        )

    capture = cv2.VideoCapture(str(path))

    try:
        if not capture.isOpened():
            raise ValueError(
                f"Không thể mở video: {path}"
            )

        fps = float(
            capture.get(cv2.CAP_PROP_FPS)
        )

        frame_count = int(
            capture.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        width = int(
            capture.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        if not math.isfinite(fps) or fps <= 0:
            raise ValueError("FPS không hợp lệ")

        if frame_count <= 0:
            raise ValueError("Video không có frame hợp lệ")

        if width <= 0 or height <= 0:
            raise ValueError("Kích thước video không hợp lệ")

        success, _ = capture.read()

        if not success:
            raise ValueError("Không đọc được frame video")

        duration = frame_count / fps

        return {
            "fps": fps,
            "frame_count": frame_count,
            "width": width,
            "height": height,
            "duration": duration
        }

    finally:
        capture.release()


def video_duration(path):
    """
    Trả về thời lượng video tính bằng giây.
    """

    return video_metadata(path)["duration"]


def list_videos(directory):
    """
    Lấy danh sách video hợp lệ theo phần mở rộng
    trong thư mục.
    """

    directory = Path(directory)

    if not directory.is_dir():
        raise FileNotFoundError(
            f"Không tìm thấy thư mục: {directory}"
        )

    extensions = {
        ".mp4",
        ".avi",
        ".mov",
        ".mkv"
    }

    return sorted(
        path for path in directory.iterdir()
        if path.is_file()
        and path.suffix.lower() in extensions
    )
