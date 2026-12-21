# Tiến độ — ĐỨC

**Nhánh:** `feature/indexing-ui`
**Phạm vi:** Stage 3 (Hamming, K-Means, Storage) và Stage 5 (GUI Tkinter/ttk, kịch bản demo)

## Danh sách công việc

- [x] Tạo nhánh cá nhân `feature/indexing-ui` từ `main` và đọc đầy đủ tài liệu quy ước.
- [x] Viết `algorithms/hamming.py` (`hamming_distance`) kiểm tra độ dài và ký tự `'0'`/`'1'`.
- [x] Viết `algorithms/kmeans.py` (`l2_normalize`, `build_keyframe_vector`, `kmeans`, `build_video_index`, `select_candidates`) bằng Python thuần, xử lý cụm rỗng, seed cố định `42`, giới hạn `30` vòng lặp.
- [x] Viết `utils/storage.py` (`load_json`, `save_json`, `file_sha256`, `file_fingerprint`, `build_cache_signature`, `load_cache_if_valid`, `save_cache`) ghi nguyên tử qua tệp tạm + `os.replace`.
- [x] Viết `interface.py` bằng Tkinter/ttk với worker thread, `queue.Queue`, `root.after`, khóa nút khi đang chạy, bảng Top 5, mở video theo hệ điều hành không dùng `shell=True`, và chế độ callback stub ghi nhãn rõ ràng khi chưa nối backend.
- [x] Viết unit test trong `tests/test_hamming.py`, `tests/test_kmeans.py`, `tests/test_storage.py`, `tests/test_interface.py` (18 test đều đạt) và kiểm tra hiển thị cửa sổ Tkinter trên Windows.
- [x] Cập nhật `docs/DUC_PROGRESS.md`, `docs/DUC_REPORT.md`, `docs/DUC_HANDOVER.md`.
- [ ] Chụp ảnh màn hình GUI thực tế sau khi tích hợp đủ backend (`retrieval.py`, `config.py`, `frame_extraction`, `hsv_histogram`, `lbp`, `phash`) và video kho thật.
- [ ] Đẩy nhánh `feature/indexing-ui` và tạo PR để Nguyên duyệt (chờ xác nhận push).
