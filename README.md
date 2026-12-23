# Multimedia

## VideoRetrieval

Mục tiêu là tìm video gốc và khoảng thời gian khớp với một đoạn video truy vấn.

Sau khi pull nhánh `main`, cài môi trường, tải video nguồn từ Drive của nhóm và chạy `python prepare_queries.py` nếu thiếu clip truy vấn. Từ thư mục gốc trên Windows, chạy `.\.venv\Scripts\python.exe main.py --gui` và chọn `data/queries/query_005.mp4` để thử tìm kiếm.

## Đọc kết quả

Chọn chế độ rồi nhấn **Tìm kiếm**. **Tìm video gốc** (mặc định) yêu cầu điểm từ 0,88. **Tìm video tương tự** hạ ngưỡng xuống 0,70 để xem các cảnh gần nhau về màu sắc, kết cấu và bố cục. Hai chế độ dùng cùng công thức, không nhận diện chủ đề. Trên CLI thêm `--mode similar` sau đường dẫn truy vấn để tìm cảnh tương tự.

Top K là số dòng tối đa. Mỗi đoạn phải dài từ 70% đến 130% thời lượng truy vấn. Có thể nhận ít hơn K dòng hoặc thông báo không tìm thấy. Khi bật K-Means, có thể bỏ sót ứng viên. Bỏ chọn để tìm trên toàn kho. Các tham số nằm trong `config.py` và không yêu cầu tạo lại chỉ mục.

Chọn một kết quả rồi bấm **So sánh song song**. Bên trái là truy vấn, bên phải là đoạn nguồn. Kéo thanh hoặc dùng phím mũi tên để tua cả hai. Thời gian bên phải là mốc trong video gốc. Trình xem đồng bộ theo tỷ lệ thời lượng, không tái hiện từng bước DTW. Phím cách để phát hoặc tạm dừng. Nút **Mở video kết quả** vẫn cho phép xem toàn bộ video nguồn.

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
| Nguyên | Cosine, khoảng cách frame, DTW, backend và tích hợp | Nguyen |

Xem [hướng dẫn triển khai](HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md) để tra cứu API, cấu trúc dữ liệu và quy trình Git. Cập nhật tiến độ, báo cáo và bàn giao trong [docs](docs/).

## Kiểm tra bản tích hợp

```sh
python main.py --help
python -m unittest discover -s tests -p "test_*.py" -v
```

Chạy từ thư mục dự án sau khi chuẩn bị video nguồn. Thêm `--no-index` vào lệnh truy vấn để so sánh với quét toàn bộ kho.

```sh
python main.py --build-index --video-dir database/videos
python main.py --query data/queries/query_001.mp4 --video-dir database/videos --top-k 5
python main.py --gui
```

## Tạo clip thử và đánh giá

Khi chưa có clip truy vấn, chạy `python prepare_queries.py` để tạo các MP4 còn thiếu từ video nguồn và mốc trong `data/ground_truth.json`. Công cụ bỏ qua file đã có. Không trộn hai bộ clip khi so sánh kết quả. Bản thử dùng video không tiếng, 320×192 hoặc 192×320, khoảng 8 FPS, lấy mẫu gần nhất theo mốc cắt. Khung hình được co giãn theo hai chiều. Mốc thực tế có thể lệch do làm tròn frame.

Chạy `python evaluation.py --output results/local` để so sánh bật và tắt K-Means ở chế độ tìm video gốc. Mỗi truy vấn có một video đúng. Precision@5 dùng mẫu số 5. Lỗi truy vấn được tính là trượt và có cột ghi nguyên nhân. Sai số và IoU chỉ tính khi tìm thấy nguồn trong Top 5. Thời gian lập chỉ mục khi đã có cache chỉ phản ánh chi phí nạp lại.
