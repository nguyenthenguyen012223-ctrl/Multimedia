# Multimedia

## VideoRetrieval

Mục tiêu là tìm video gốc và khoảng thời gian khớp với một đoạn video truy vấn.

Dự án đang ở bước dựng khung. Các tệp Python còn trống, chưa có chức năng chạy hoặc bộ kiểm thử. Hai tệp JSON chỉ là mẫu rỗng.

## Chuẩn bị môi trường

Dùng Python 3.11 và Tkinter. Tạo môi trường bằng `python -m venv .venv`, kích hoạt rồi chạy `python -m pip install -r requirements.txt`.

Đặt video gốc trong `database/videos/` và đoạn truy vấn trong `data/queries/`. Nhóm chia sẻ video qua Drive. Cache trong `database/features/` và `database/index/` chỉ lưu trên máy cá nhân.

## Phân công

| Thành viên | Công việc | Nhánh |
|---|---|---|
| Tân | Dữ liệu, tiền xử lý, thực nghiệm | feature/video-preprocessing |
| Hiếu | Đặc trưng hình ảnh | feature/visual-features |
| Đức | Độ tương tự, lập chỉ mục, giao diện | feature/indexing-ui |
| Nguyên | DTW, tìm kiếm và tích hợp | feature/retrieval |

Xem [hướng dẫn triển khai](HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md) để tra cứu API, cấu trúc dữ liệu và quy trình Git. Cập nhật tiến độ, báo cáo và bàn giao trong [docs](docs/).
