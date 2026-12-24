# Bàn giao phần Đức (Stage 3 & Stage 5)

**Nhánh:** `feature/indexing-ui`
**Người nhận chính:** Nguyên (Leader — tích hợp `cosine.py`, `retrieval.py`, `main.py`) và cả nhóm khi chạy demo.

## 1. Các tệp sở hữu

- `algorithms/hamming.py`
- `algorithms/kmeans.py`
- `utils/storage.py`
- `interface.py`
- `tests/test_hamming.py`
- `tests/test_kmeans.py`
- `tests/test_storage.py`
- `tests/test_interface.py`
- `docs/DUC_PROGRESS.md`, `docs/DUC_REPORT.md`, `docs/DUC_HANDOVER.md`, `docs/DUC_GUI_REAL.png`

## 2. API công khai và cách gọi

### `algorithms/hamming.py`
- `hamming_distance(a: str, b: str) -> int`
  - Nhận hai chuỗi bit `'0'`/`'1'` cùng độ dài khác rỗng (pHash 64 bit); ném `ValueError` nếu sai kiểu, khác độ dài hoặc có ký tự ngoài `'0'`/`'1'`.
  - Ví dụ:
    ```python
    from algorithms.hamming import hamming_distance
    dist = hamming_distance("0" * 64, "1" + "0" * 63)  # -> 1
    ```

### `algorithms/kmeans.py`
- `kmeans(vectors, k, seed=42, max_iter=30) -> {"centroids": list[list[float]], "labels": list[int]}`
- `l2_normalize(vector) -> list[float]`
- `build_keyframe_vector(frame) -> list[float]` (nối L2-norm `hsv` + L2-norm `lbp`)
- `build_video_index(sources, k, seed=42, max_iter=30) -> {"centroids": list[list[float]], "postings": dict[str, list[str]]}`
  - Khớp trực tiếp lời gọi trong `retrieval.py` của Nguyên (`sources` ánh xạ `video_id -> bản ghi mục 1.3`, chỉ lấy `keyframe_indices` để fit).
- `select_candidates(query, index, limit) -> list[str]`
  - Khớp trực tiếp lời gọi trong `retrieval.py` của Nguyên (`query` là bản ghi mục 1.3, trả tối đa `limit` `video_id` theo số lần khớp cụm giảm dần, tie-break `video_id` tăng dần, tự bù từ kho nếu thiếu).
  - Ví dụ:
    ```python
    from algorithms.kmeans import build_video_index, select_candidates
    index = build_video_index(sources, k=8, seed=42)
    candidates = select_candidates(query_record, index, limit=10)
    ```

### `utils/storage.py`
- `load_json(path) -> dict` — ném `FileNotFoundError` nếu thiếu tệp, `ValueError` nếu JSON hỏng hoặc không phải `dict`.
- `save_json(path, record) -> None` — ghi nguyên tử qua tệp tạm cùng thư mục + `os.replace`.
- Bổ sung: `file_sha256(path)`, `file_fingerprint(path, include_hash=False)`, `build_cache_signature(schema_version, feature_params, file_fingerprints)`, `load_cache_if_valid(path, expected_signature)`, `save_cache(path, signature, data)`.

### `interface.py`
- `run_gui(build_index=None, search=None)`
  - Khớp lời gọi `interface.run_gui(retrieval.build_index, retrieval.search)` trong `main.py`.
  - Chạy trực tiếp `python interface.py` sẽ bật chế độ test stub có ghi nhãn rõ ràng.
- Các hàm hỗ trợ đã tách để dễ test: `format_results_for_table(results)`, `resolve_video_path(video_dir, video_id)` (bắt buộc đường dẫn nằm trong `video_dir`), `open_video_file(path)` (kiểm tra phần mở rộng video hợp lệ trước khi gọi trình phát), `make_stub_callbacks()`, lớp `VideoRetrievalApp` (lưu `_result_dir` theo từng lượt tìm kiếm).

## 3. Phụ thuộc

- Chỉ dùng thư viện chuẩn Python: `math`, `random`, `json`, `os`, `sys`, `hashlib`, `tempfile`, `pathlib`, `subprocess`, `threading`, `queue`, `tkinter` (`ttk`, `filedialog`, `messagebox`), `unittest`.
- Không import NumPy, SciPy, scikit-learn, Pillow hay OpenCV.

## 4. Lệnh kiểm thử và kết quả thật

- Lệnh kiểm thử (trong `.venv` đã cài `opencv-python 4.14.0`):
  ```powershell
  .\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
  ```
- Kết quả trên máy Windows (Python `3.12.16`):
  - `Ran 96 tests in 0.732s — OK` (toàn bộ 96 test toàn dự án đều đạt; riêng 4 module của Đức đạt **21/21**: `test_hamming.py`: 3, `test_kmeans.py`: 6, `test_storage.py`: 4, `test_interface.py`: 8).
- Kiểm thử GUI tích hợp với `retrieval.build_index` / `retrieval.search` trên 5 video MP4 thật (`video_005.mp4`, `video_013.mp4`–`video_016.mp4`) + `query_005.mp4`: lập chỉ mục `5 video, 5 cụm` (`9.93s`), tìm kiếm ra `video_005.mp4` hạng 1 (`score=0.9490`, `9.50–14.00s`, `0.57s`), mở `Player` thành công, xử lý lỗi video hỏng an toàn; ảnh chụp tại `docs/DUC_GUI_REAL.png`.

## 5. Hạn chế và việc chưa xong

- Cần push bản cập nhật mới nhất trên nhánh `feature/indexing-ui` và tạo PR để Nguyên duyệt merge vào `main`.
