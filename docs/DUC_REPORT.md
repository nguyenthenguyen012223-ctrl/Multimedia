# Báo cáo phần việc của Đức (Stage 3 & Stage 5)

## 1. Khoảng cách Hamming (`algorithms/hamming.py`)

- Hàm `hamming_distance(a, b)` đếm số vị trí bit khác nhau giữa hai chuỗi nhị phân `a` và `b`.
- Kiểm tra chặt chẽ kiểu `str`, khác rỗng, bằng độ dài và chỉ chứa ký tự `'0'` hoặc `'1'`.
- Với pHash 64 bit, kết quả nằm trong `[0, 64]` để `frame_distance` chia cho `64` kết hợp cùng HSV và LBP với trọng số `0.3`.

## 2. Phân cụm K-Means và lọc ứng viên (`algorithms/kmeans.py`)

- **Chuẩn hóa từng khối:** `build_keyframe_vector(frame)` lấy `frame["hsv"]` (72 chiều) và `frame["lbp"]` (256 chiều), chuẩn hóa L2 riêng từng khối bằng `l2_normalize` (có chia tỷ lệ theo trị tuyệt đối lớn nhất để tránh tràn/triệt tiêu số học; vector 0 giữ nguyên toàn `0.0`), rồi nối lại thành vector 328 chiều.
- **Thuật toán K-Means Euclidean (`kmeans`):**
  - Tự viết hoàn toàn bằng Python thuần (`math`, `random`), không dùng NumPy hay scikit-learn.
  - Khởi tạo `k` tâm từ mẫu bằng `random.Random(seed).sample(...)` (mặc định `seed=42`).
  - Lặp tối đa `max_iter=30` vòng: gán mỗi điểm vào tâm gần nhất theo bình phương khoảng cách Euclidean; nếu có cụm rỗng, chọn điểm xa tâm hiện tại nhất (ưu tiên từ cụm có trên 1 phần tử) để khởi tạo lại tâm cụm rỗng; cập nhật tâm bằng trung bình cộng; dừng sớm khi nhãn không đổi và không có cụm rỗng cần dịch chuyển.
- **Chỉ mục và lọc ứng viên (`build_video_index`, `select_candidates`):**
  - `build_video_index(sources, k, seed=42)` chỉ lấy các frame có chỉ số trong `keyframe_indices` của từng video nguồn để fit, trả về `centroids` và `postings` (`str(cluster_id) -> danh sách video_id đã sắp xếp`) hoàn toàn tương thích JSON.
  - `select_candidates(query, index, limit)` chuẩn hóa từng khối keyframe truy vấn theo đúng quy tắc của index, tìm cụm gần nhất, đếm số lần khớp cụm của mỗi `video_id`, xếp giảm dần theo số lần khớp rồi tăng dần theo `video_id`; nếu chưa đủ `limit`, bổ sung từ toàn bộ video trong `postings` theo thứ tự `video_id`.

## 3. Lưu trữ JSON và cache (`utils/storage.py`)

- `save_json(path, record)` tạo thư mục cha nếu thiếu, ghi ra tệp tạm trong cùng thư mục (`allow_nan=False`, UTF-8), `flush` + `os.fsync`, rồi hoán đổi nguyên tử bằng `os.replace`. Nếu lỗi trong quá trình ghi, tệp đích cũ không bị hỏng và tệp tạm được dọn dẹp.
- `load_json(path)` đọc UTF-8 và kiểm tra nội dung gốc là `dict`; báo `FileNotFoundError` nếu thiếu tệp hoặc `ValueError` nếu JSON hỏng / sai kiểu.
- Bổ sung `file_fingerprint`, `file_sha256`, `build_cache_signature`, `load_cache_if_valid`, `save_cache` để tự động hủy cache khi đổi `schema_version`, tham số đặc trưng hoặc tệp nguồn.

## 4. Giao diện Tkinter/ttk (`interface.py`)

- Hàm `run_gui(build_index=None, search=None)` nhận đúng cặp callback của backend (`retrieval.build_index`, `retrieval.search`). Khi chưa truyền backend, giao diện tự bật callback stub và hiển thị banner cảnh báo **CHẾ ĐỘ TEST (STUB)** màu nổi bật để không nhầm với kết quả thật.
- Tác vụ nặng (`build_index`, `search`) chạy trong `threading.Thread(daemon=True)`, đẩy kết quả/lỗi vào `queue.Queue`, và hàm `_poll_queue` dùng `root.after(50, ...)` cập nhật `ttk.Treeview` Top 5, khóa các nút thao tác trong lúc chạy và mở khóa khi xong hoặc lỗi.
- Mở video nguồn/truy vấn bằng `os.startfile` trên Windows hoặc `subprocess.Popen(["open"/"xdg-open", path])` trên macOS/Linux (không `shell=True`), đồng thời hiển thị rõ mốc `start_time` – `end_time` (giây) và lưu ý trình phát mặc định có thể không tự tua.

## 5. Kết quả kiểm thử thực tế

- Môi trường chạy: Windows, Python `3.12.16` (Tkinter khả dụng).
- Lệnh đã chạy: `python -m unittest discover -s tests -p "test_*.py" -v`
- Kết quả thật: **18/18 test đạt (`OK` trong `0.408s`)** trên dữ liệu tổng hợp/giả lập (`test_hamming.py`: 3, `test_kmeans.py`: 6, `test_storage.py`: 4, `test_interface.py`: 5).
- Kiểm tra hiển thị GUI trực tiếp trên màn hình Windows (`VideoRetrievalApp(root)` + `root.update()`): cửa sổ dựng thành công kích thước `783x495+156+156`, đủ 6 cột bảng `rank, video_id, score, start_time, end_time, cost`, chế độ stub hoạt động bình thường.

## 6. Kịch bản demo đề xuất (khi tích hợp đủ 4 nhánh)

1. Mở ứng dụng bằng `python main.py --gui` (hoặc chạy `python interface.py` để kiểm tra riêng giao diện stub).
2. Chọn thư mục kho nguồn `database/videos` và nhấn **Lập chỉ mục** -> quan sát nút bị khóa trong lúc chạy, thông báo số video và số cụm hoàn tất.
3. Chọn một video truy vấn mẫu trong `data/queries/`, bật **Dùng chỉ mục K-Means**, giữ `Top K = 5`, nhấn **Tìm kiếm**.
4. Quan sát bảng Top 5 hiển thị `video_id`, `score`, `start_time`, `end_time`, `cost`; chọn dòng đứng đầu để xem mốc thời gian gợi ý ở thanh trạng thái dưới cùng.
5. Nhấn đúp dòng kết quả (hoặc **Mở video kết quả**) và **Mở video truy vấn** để đối chiếu trực quan đoạn video khớp tại mốc thời gian hiển thị.
6. Bỏ chọn **Dùng chỉ mục K-Means** và tìm lại để so sánh kết quả/tốc độ khi quét toàn bộ kho.

## 7. Hạn chế và phần còn thiếu

- Chưa chạy end-to-end trên kho video MP4 thật vì nhánh `feature/indexing-ui` tách từ `main` hiện chưa merge code của Tân, Hiếu và Nguyên.
- Lọc ứng viên K-Means là tìm kiếm xấp xỉ: có thể bỏ sót video đúng nếu keyframe truy vấn rơi vào cụm khác ranh giới trước khi đạt `CANDIDATE_LIMIT`.
- Chưa đính kèm ảnh chụp màn hình GUI chạy với dữ liệu thật; cần chụp bổ sung sau khi Leader merge 4 nhánh.
