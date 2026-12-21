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
- `docs/DUC_PROGRESS.md`, `docs/DUC_REPORT.md`, `docs/DUC_HANDOVER.md`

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
- Các hàm hỗ trợ đã tách để dễ test: `format_results_for_table(results)`, `resolve_video_path(video_dir, video_id)`, `open_video_file(path)`, `make_stub_callbacks()`, lớp `VideoRetrievalApp`.

## 3. Phụ thuộc

- Chỉ dùng thư viện chuẩn Python: `math`, `random`, `json`, `os`, `sys`, `hashlib`, `tempfile`, `pathlib`, `subprocess`, `threading`, `queue`, `tkinter` (`ttk`, `filedialog`, `messagebox`), `unittest`.
- Không import NumPy, SciPy, scikit-learn, Pillow hay OpenCV.

## 4. Lệnh kiểm thử và kết quả thật

- Lệnh kiểm thử:
  ```powershell
  python -m unittest discover -s tests -p "test_*.py" -v
  ```
- Kết quả trên máy Windows (Python `3.12.16`):
  - `Ran 18 tests in 0.408s — OK` (toàn bộ 18 test trong `test_hamming.py`, `test_kmeans.py`, `test_storage.py`, `test_interface.py` đều đạt).
- Kiểm tra khởi tạo cửa sổ Tkinter: `VideoRetrievalApp` hiển thị bình thường (`783x495+156+156`), đủ cột bảng Top 5 và chế độ stub.

## 5. Hạn chế và việc chưa xong

- Chưa kiểm thử tích hợp thực tế với `retrieval.py` và kho video thật trên nhánh này (cần Leader merge các nhánh để chạy end-to-end).
- Chưa chụp ảnh màn hình GUI chạy trên video thật để đưa vào slide/Word cho Hiếu; sẽ bổ sung sau khi ghép đủ pipeline.
- Cần đẩy nhánh `feature/indexing-ui` lên remote và tạo PR để Nguyên review trước khi merge vào `main`.
