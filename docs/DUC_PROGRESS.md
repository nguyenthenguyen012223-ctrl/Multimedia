# Tiến độ — ĐỨC

**Nhánh:** `feature/indexing-ui`
**Phạm vi:** Stage 3 (Hamming, K-Means, Storage) và Stage 5 (GUI Tkinter/ttk, kịch bản demo)

## Danh sách công việc

- [x] Tạo nhánh cá nhân `feature/indexing-ui` từ `main` và đọc đầy đủ tài liệu quy ước.
- [x] Viết `algorithms/hamming.py` (`hamming_distance`) kiểm tra độ dài và ký tự `'0'`/`'1'`.
- [x] Viết `algorithms/kmeans.py` (`l2_normalize`, `build_keyframe_vector`, `kmeans`, `build_video_index`, `select_candidates`) bằng Python thuần, xử lý cụm rỗng, seed cố định `42`, giới hạn `30` vòng lặp.
- [x] Viết `utils/storage.py` (`load_json`, `save_json`, `file_sha256`, `file_fingerprint`, `build_cache_signature`, `load_cache_if_valid`, `save_cache`) ghi nguyên tử qua tệp tạm + `os.replace`.
- [x] Viết `interface.py` bằng Tkinter/ttk với worker thread, `queue.Queue`, `root.after`, khóa nút khi đang chạy, bảng Top 5, mở video theo hệ điều hành không dùng `shell=True`, và chế độ callback stub ghi nhãn rõ ràng khi chưa nối backend.
- [x] Viết unit test trong `tests/test_hamming.py`, `tests/test_kmeans.py`, `tests/test_storage.py`, `tests/test_interface.py` và chạy đủ bộ test toàn dự án (**95/95 test đạt** trong `.venv` với `opencv-python 4.14.0`).
- [x] Hoàn tất 3 mục sau review trong `docs/YEU_CAU_SAU_REVIEW.md`: khóa mở kết quả theo thư mục `_result_dir` đã tìm, từ chối file ngoài kho và file không phải video trước khi mở trình phát mặc định / trình xem, bổ sung unit test tương ứng.
- [x] Chạy thử GUI tích hợp với `retrieval.build_index` / `retrieval.search` trên 5 video MP4 thật (`video_005.mp4`, `video_013.mp4`–`video_016.mp4`) và đoạn truy vấn `query_005.mp4`, kiểm tra mở `Player` và xử lý video hỏng, chụp ảnh màn hình tại `docs/DUC_GUI_REAL.png`.
- [x] Cập nhật `docs/DUC_PROGRESS.md`, `docs/DUC_REPORT.md`, `docs/DUC_HANDOVER.md`.
- [ ] Đẩy nhánh `feature/indexing-ui` sau review và tạo PR cập nhật để Nguyên duyệt.
