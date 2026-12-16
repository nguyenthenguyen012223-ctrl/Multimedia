# Tiến độ thực hiện - Tân

## Phạm vi nhiệm vụ
- Stage 0: Dataset.
- Stage 1: Video preprocessing.
- Stage 6: Evaluation.

## Checklist
- [ ] Chuẩn bị môi trường.
- [ ] Thu thập video nguồn.
- [ ] Tạo video truy vấn.
- [ ] Xây dựng manifest và ground truth.
- [ ] Video utilities.
- [ ] Frame Extraction.
- [ ] Shot Detection.
- [ ] Keyframe Extraction.
- [ ] Unit test.
- [ ] Evaluation.
- [ ] Thực nghiệm.
- [ ] Báo cáo và bàn giao.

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

- Tổng số video kiểm thử: [Điền số liệu thực tế].
- Số video thành công: [Điền số liệu thực tế].
- Số video lỗi: [Điền số liệu thực tế].
- Tổng số frame lấy mẫu: [Điền số liệu thực tế].
- Tổng số cảnh: [Điền số liệu thực tế].
- Tổng số keyframe: [Điền số liệu thực tế].
- Tỷ lệ giảm số frame: [Điền số liệu thực tế].
- Tổng thời gian xử lý: [Điền số liệu thực tế].

### Hạn chế

- Chỉ lựa chọn một keyframe cho mỗi cảnh nên có thể bỏ qua một số nội dung quan trọng trong cảnh dài.
- Histogram mức xám chưa thể hiện được đầy đủ màu sắc và cấu trúc không gian.
- Chất lượng keyframe phụ thuộc vào kết quả của Shot Boundary Detection.
- Keyframe chỉ dùng cho lập chỉ mục, không thay thế chuỗi frame lấy mẫu đều của Subsequence DTW.

### Công việc tiếp theo

- Xây dựng bộ Unit Test cho toàn bộ module tiền xử lý.
- Bàn giao API tiền xử lý để Nguyên tích hợp vào backend.