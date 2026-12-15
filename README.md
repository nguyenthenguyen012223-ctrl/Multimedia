# Multimedia

## VideoRetrieval

Mục tiêu là tìm video gốc và khoảng thời gian khớp với một đoạn video truy vấn.

Đã có Cosine Similarity, frame_distance, Subsequence DTW, backend và CLI. Kiểm thử độc lập dùng dữ liệu giả lập. Xử lý video thật và mở GUI còn chờ các [module tích hợp](docs/NGUYEN_HANDOVER.md).

## Chuẩn bị môi trường

Dùng Python 3.11 và Tkinter. Tạo môi trường bằng `python -m venv .venv`, kích hoạt rồi chạy `python -m pip install -r requirements.txt`.

Đặt video gốc trong `database/videos/` và đoạn truy vấn trong `data/queries/`. Nhóm chia sẻ video qua Drive. Cache trong `database/features/` và `database/index/` chỉ lưu trên máy cá nhân.

## Phân công

Tân và Hiếu mỗi người phụ trách 3 công đoạn, Đức và Nguyên mỗi người phụ trách 2 công đoạn. Mỗi thành viên tự tạo nhánh khi bắt đầu làm.

| Thành viên | Công việc | Nhánh |
|---|---|---|
| Tân | Tách frame, phát hiện cảnh, chọn keyframe, dữ liệu và thực nghiệm | feature/video-preprocessing |
| Hiếu | HSV, LBP, pHash, báo cáo và slide | feature/visual-features |
| Đức | Hamming, K-Means, lưu trữ, GUI và kịch bản demo | feature/indexing-ui |
| Nguyên | Cosine, khoảng cách frame, DTW, backend và tích hợp | feature/retrieval |

Xem [hướng dẫn triển khai](HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md) để tra cứu API, cấu trúc dữ liệu và quy trình Git. Cập nhật tiến độ, báo cáo và bàn giao trong [docs](docs/).

## Kiểm tra phần Nguyên

```sh
python main.py --help
python -m unittest discover -s tests -p "test_*.py" -v
```

Sau khi ghép các module và có dữ liệu thật, chạy từ thư mục dự án. Thêm `--no-index` vào lệnh truy vấn để so sánh với quét toàn bộ kho.

```sh
python main.py --build-index --video-dir database/videos
python main.py --query data/queries/query_001.mp4 --video-dir database/videos --top-k 5
python main.py --gui
```
