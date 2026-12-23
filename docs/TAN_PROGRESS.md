# Tiến độ thực hiện - Tân

## Phạm vi nhiệm vụ
- Stage 0: Dataset.
- Stage 1: Video preprocessing.
- Stage 6: Evaluation.

## Checklist nghiệm thu

- [x] Chuẩn bị môi trường.
- [x] Thu thập 20 video nguồn.
- [x] Chuẩn bị Ground Truth cho 20 video truy vấn.
- [x] Xây dựng Dataset Manifest.
- [x] Video Utilities.
- [x] Frame Extraction.
- [x] Shot Boundary Detection.
- [x] Keyframe Extraction.
- [x] Hoàn thành 32/32 Unit Test.
- [x] Thực nghiệm tiền xử lý trên 20 video.
- [x] Merge PR giai đoạn tiền xử lý.
- [x] Tích hợp các module với backend.
- [x] Evaluation do Nguyên triển khai.
- [x] Tổng hợp kết quả thực nghiệm tích hợp.
- [x] Hoàn thiện báo cáo cá nhân.
- [x] Xác minh các URL nguồn và giấy phép còn thiếu.
- [x] Xác nhận quyền truy cập Google Drive.
- [x] Nghiệm thu PR cuối.

## Commit 04 - Video Utilities

### Công việc đã hoàn thành
- [x] Xây dựng hàm video_metadata.
- [x] Xây dựng hàm video_duration.
- [x] Xây dựng hàm list_videos.
- [x] Kiểm tra khả năng đọc video.
- [x] Xử lý đường dẫn không tồn tại.
- [x] Kiểm tra metadata không hợp lệ.

### Kết quả
- Đọc được FPS, số frame, kích thước và thời lượng.
- Giải phóng VideoCapture sau khi sử dụng.
- Đáp ứng API kết nối với backend của Nguyên.

### Hạn chế
- Thời lượng được tính dựa trên FPS và số frame.
- Video VFR có thể phát sinh sai số.

### Công việc tiếp theo
- Implement Frame Extraction với sample_fps = 2.
## Commit 05 – Frame Extraction

### Công việc đã hoàn thành
- [x] Xây dựng hàm extract_frames(path, sample_fps=2).
- [x] Đọc video tuần tự bằng OpenCV.
- [x] Lấy mẫu khung hình với tần suất mặc định 2 FPS.
- [x] Xác định chỉ số frame và timestamp tương ứng.
- [x] Chuyển đổi pixel BGR sang list Python.
- [x] Sử dụng generator để hạn chế sử dụng bộ nhớ.
- [x] Xử lý đường dẫn và tham số không hợp lệ.
- [x] Giải phóng VideoCapture sau khi xử lý.

### Kết quả kiểm thử
- Tổng số video kiểm tra: [Điền kết quả thực tế].
- Số video thành công: [Điền kết quả thực tế].
- Tổng số frame trích xuất: [Điền kết quả thực tế].
- Tổng thời gian xử lý: [Điền kết quả thực tế].

### Hạn chế
- Timestamp được tính theo frame_index/FPS, phù hợp với video CFR.
- Video VFR có thể phát sinh sai lệch thời gian.
- Quá trình chuyển đổi pixel sang list Python có thể làm tăng chi phí xử lý.

### Công việc tiếp theo
- Xây dựng Shot Boundary Detection bằng histogram mức xám 32 bin.
## Commit 06 – Shot Boundary Detection

### Công việc đã hoàn thành
- [x] Xây dựng hàm gray_histogram(pixels).
- [x] Chuyển đổi ảnh BGR sang mức xám bằng công thức toán học.
- [x] Xây dựng histogram mức xám 32 bin.
- [x] Chuẩn hóa histogram theo L1.
- [x] Xây dựng hàm histogram_distance().
- [x] Xây dựng hàm detect_shots() với threshold mặc định 0.5.
- [x] Kiểm thử histogram giống nhau và khác nhau.
- [x] Kiểm thử chuỗi frame rỗng và chuỗi một frame.
- [x] Kết hợp Frame Extraction với Shot Boundary Detection.
- [x] Tuân thủ quy định tự xây dựng thuật toán bằng Python thuần.

### Kết quả kiểm thử
- Tổng số video kiểm thử: [Điền số liệu thực tế].
- Số video xử lý thành công: [Điền số liệu thực tế].
- Số video lỗi: [Điền số liệu thực tế].
- Tổng số frame lấy mẫu: [Điền số liệu thực tế].
- Tổng số cảnh phát hiện: [Điền số liệu thực tế].
- Tổng thời gian xử lý: [Điền số liệu thực tế].

### Hạn chế
- Histogram mức xám không thể hiện đầy đủ sự khác biệt về màu sắc và cấu trúc không gian.
- Có thể bỏ sót các cảnh có phân bố mức xám tương tự nhau.
- Sự thay đổi ánh sáng đột ngột có thể bị nhận diện nhầm là chuyển cảnh.
- Lấy mẫu 2 FPS làm giới hạn độ phân giải thời gian và có thể bỏ sót cảnh rất ngắn.

### Công việc tiếp theo
- Xây dựng Keyframe Extraction dựa trên histogram trung bình của từng cảnh.
## Commit 07 – Keyframe Extraction

### Công việc đã hoàn thành

- [x] Xây dựng hàm mean_histogram().
- [x] Xây dựng hàm l1_distance().
- [x] Xây dựng hàm select_keyframes().
- [x] Tính histogram trung bình cho từng cảnh.
- [x] Lựa chọn frame có khoảng cách L1 nhỏ nhất.
- [x] Xử lý trường hợp nhiều frame có khoảng cách bằng nhau.
- [x] Kiểm tra tính hợp lệ của boundaries.
- [x] Kiểm thử chuỗi frame rỗng và cảnh có một frame.
- [x] Tích hợp Frame Extraction, Shot Detection và Keyframe Extraction.
- [x] Kiểm thử pipeline tiền xử lý trên dataset thực tế.
- [x] Xuất kết quả tiền xử lý ra results/tan_preprocessing.csv.

### Kết quả kiểm thử

Total videos: 20
Successful: 20
Failed: 0
Total sampled frames: 1624
Total shots: 25
Total keyframes: 25
Reduction: 98.46 %
Total successful processing time: 2471.48 s

### Hạn chế

- Chỉ lựa chọn một keyframe cho mỗi cảnh nên có thể bỏ qua một số nội dung quan trọng trong cảnh dài.
- Histogram mức xám chưa thể hiện được đầy đủ màu sắc và cấu trúc không gian.
- Chất lượng keyframe phụ thuộc vào kết quả của Shot Boundary Detection.
- Keyframe chỉ dùng cho lập chỉ mục, không thay thế chuỗi frame lấy mẫu đều của Subsequence DTW.

### Công việc tiếp theo

- Xây dựng bộ Unit Test cho toàn bộ module tiền xử lý.
- Bàn giao API tiền xử lý để Nguyên tích hợp vào backend.

## Commit 08 – Unit Test Video Preprocessing

### Công việc đã hoàn thành

- [x] Xây dựng bộ Unit Test bằng thư viện unittest.
- [x] Kiểm thử module Video Utilities.
- [x] Kiểm thử module Frame Extraction.
- [x] Kiểm thử module Shot Boundary Detection.
- [x] Kiểm thử module Keyframe Extraction.
- [x] Kiểm thử kết hợp Shot Detection và Keyframe Extraction.
- [x] Sử dụng Mock VideoCapture để kiểm thử độc lập.
- [x] Kiểm thử các trường hợp dữ liệu đầu vào không hợp lệ.
- [x] Chạy thành công toàn bộ 32 trường hợp kiểm thử.

### Kết quả kiểm thử

| Module | Tổng số test | Thành công | Thất bại |
|---|---:|---:|---:|
| Video Utilities | 4 | 4 | 0 |
| Frame Extraction | 5 | 5 | 0 |
| Shot Boundary Detection | 12 | 12 | 0 |
| Keyframe Extraction | 10 | 10 | 0 |
| Preprocessing Pipeline | 1 | 1 | 0 |
| Tổng cộng | 32 | 32 | 0 |

- Tỷ lệ kiểm thử thành công: 100%.
- Thời gian thực hiện: 0.061 giây.
- Kết quả unittest: OK.
- File lưu kết quả: results/tan_unit_tests.txt.

### Đánh giá

Toàn bộ 32 trường hợp kiểm thử đều thành công, cho thấy các module tiền xử lý đáp ứng những yêu cầu chức năng đã được kiểm tra và có khả năng xử lý các trường hợp đặc biệt. Kết quả tạo cơ sở cho việc tích hợp các module vào hệ thống VideoRetrieval.

Các Unit Test sử dụng dữ liệu mẫu và Mock VideoCapture, chưa thay thế việc đánh giá độ chính xác trên toàn bộ dataset thực tế.

### Công việc tiếp theo

- Bàn giao các module tiền xử lý cho Nguyên.
- Xây dựng module Evaluation.
- Kiểm thử các chỉ số đánh giá.
- Thực nghiệm so sánh tìm kiếm có và không có K-Means Index.

## Giai đoạn hoàn thiện và nghiệm thu

- Module tiền xử lý đã được merge vào main qua PR #2.
- Tổng số video xử lý thành công: 20/20.
- Tổng số frame lấy mẫu: 1624.
- Tổng số cảnh và keyframe: 25.
- Tỷ lệ giảm khung hình cho lập chỉ mục: 98.46%.
- Unit Test tiền xử lý: 32/32.
- Nguyên đã hoàn thành Evaluation và tích hợp backend.
- Kết quả thực nghiệm: results/bounded/.
- Báo cáo cá nhân: docs/TAN_REPORT.md.
- Tài liệu bàn giao: docs/TAN_HANDOVER.md.

Các thông tin nguồn và giấy phép chưa xác minh cần
được thông báo cho trưởng nhóm trước khi demo.