# Bàn giao Stage 2 — Nguyễn Văn Hiếu

Chạy từ thư mục gốc của repo. Ba hàm dùng Python thuần, chỉ cần thư viện chuẩn. Nhóm đề xuất Python 3.11, máy kiểm thử dùng 3.12.16.

```python
from algorithms.hsv_histogram import hsv_histogram
from algorithms.lbp import lbp_histogram
from algorithms.phash import phash
from utils.image_utils import resize

def describe(frame):
    pixels = frame["pixels"]
    small = resize(pixels, 64, 64)
    return {
        "frame_index": frame["frame_index"],
        "timestamp": frame["timestamp"],
        "hsv": hsv_histogram(small),
        "lbp": lbp_histogram(small),
        "phash": phash(pixels),
    }

red = [[[0, 0, 255] for _ in range(3)] for _ in range(3)]
sample = describe({"frame_index": 0, "timestamp": 0.0, "pixels": red})
assert sample["hsv"][8] == sample["lbp"][255] == 1.0
assert sample["phash"] == "1" + "0" * 63
```

Áp dụng cùng quy tắc thu nhỏ `64×64` cho cả video nguồn và đoạn truy vấn trước khi tính HSV/LBP (trên ảnh lớn như `video_010.mp4`, LBP giữa ảnh gốc và ảnh thu nhỏ lệch mạnh). Trong luồng tích hợp thực tế của `retrieval.py`, `extract_frames(path, 2, output_size=64)` lấy mẫu láng giềng gần nhất trực tiếp từ bộ đệm giải mã về `64×64`, sau đó `phash` thu tiếp về `32×32` (khớp với lấy mẫu trực tiếp `32×32` từ ảnh gốc). Mỗi hàng đầu vào phải là list có cùng chiều rộng, mỗi pixel là list ba số nguyên BGR từ 0 đến 255. Ảnh rỗng, sai cấu trúc hoặc sai miền giá trị gây `ValueError`. LBP yêu cầu ít nhất 3×3.

| Tệp | Đầu ra |
|---|---|
| [image_utils.py](../utils/image_utils.py) | Kích thước, resize, ảnh xám, chuyển màu từng pixel |
| [hsv_histogram.py](../algorithms/hsv_histogram.py) | 72 số thực chuẩn hóa L1 |
| [lbp.py](../algorithms/lbp.py) | 256 số thực chuẩn hóa L1 |
| [phash.py](../algorithms/phash.py) | Chuỗi 64 bit, giữ cả số 0 đầu |

Dùng cùng cách chuẩn bị ảnh nguồn và truy vấn. Đức chuẩn hóa L2 từng khối HSV và LBP của keyframe trước khi nối thành 328 chiều cho K-Means. Nguyên giữ hai histogram gốc và pHash cho toàn bộ chuỗi lấy mẫu khi chạy DTW.

## Chạy lại

```powershell
python -S -m unittest discover -s tests -p "test_visual_features.py" -v
python -S -m tests.benchmark_visual_features
```

Tùy chọn `-S` giúp kiểm tra độc lập với các gói cài ngoài. 12/12 ca đạt (bao gồm ca kiểm tra đồng bộ `describe()` trên ảnh lớn hơn `64×64`). [Báo cáo](HIEU_REPORT.md) ghi thời gian đo trên ảnh tự tạo và frame Full HD / 4K thật.

## Còn cần xác nhận

- Nhận đầy đủ kết quả thực nghiệm, sơ đồ tích hợp và ảnh GUI để hoàn thiện Word và slide nhóm.
