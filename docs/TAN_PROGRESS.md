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