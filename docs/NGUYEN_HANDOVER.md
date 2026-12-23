# Bàn giao phần Nguyên

## API trong retrieval.py

- `build_index(video_dir)` trả về video_count, cluster_count và schema_version.
- `search(query_path, video_dir, top_k=5, use_index=True)` trả về danh sách kết quả theo mục 1.3. Dùng False để quét toàn bộ nguồn. Đường dẫn tương đối tính từ thư mục dự án.
- `algorithms.subsequence_dtw.subsequence_dtw(query, source)` nhận hai danh sách frame đặc trưng, trả cost, start_index và end_index tính cả hai đầu. Chuỗi rỗng gây ValueError.

## Các hàm cần kết nối

Các hàm đã có trong mục 1.3 giữ nguyên chữ ký. Dưới đây là quy ước bổ sung đề xuất cho các module còn trống. Đường dẫn truyền vào là pathlib.Path.

| Phụ trách | Hàm | Kết quả |
|---|---|---|
| Tân | utils.video_utils.video_duration(path) | Số giây của video |
| Tân | algorithms.shot_detection.gray_histogram(pixels) | Histogram xám 32 bin chuẩn hóa |
| Hiếu | utils.image_utils.resize(pixels, width, height) | Ảnh BGR dạng list |
| Đức | algorithms.hamming.hamming_distance(a, b) | Số bit khác nhau giữa hai pHash |
| Nguyên | algorithms.cosine.cosine_similarity(a, b), algorithms.cosine.frame_distance(a, b) | Tính Cosine và kết hợp với Hamming cho DTW |
| Đức | algorithms.kmeans.build_video_index(sources, k, seed) | Dict chứa centroids và postings có thể ghi JSON. sources ánh xạ tên video sang bản ghi mục 1.3. Chỉ lấy keyframe để fit |
| Đức | algorithms.kmeans.select_candidates(query, index, limit) | Danh sách tên video theo ưu tiên. query là bản ghi video mục 1.3 |
| Đức | utils.storage.load_json(path), save_json(path, record) | Đọc dict và ghi nguyên tử qua file tạm. record chứa signature và data |
| Đức | interface.run_gui(build_index, search) | Mở GUI với hai callback theo thứ tự đã ghi |

Backend chuyển ảnh gốc cho phash và ảnh 64×64 cho HSV, LBP, histogram cảnh. Đổi SCHEMA_VERSION khi thay đổi cách biểu diễn đặc trưng. Cache tách riêng theo đường dẫn kho nguồn.

## Kiểm tra

Chạy `python -m unittest discover -s tests -p "test_*.py" -v`. Bộ test dùng mock cho các module của nhóm. Sau khi ghép module, chạy các lệnh trong README trên video thật, so sánh hai chế độ tìm kiếm, kiểm tra thời gian khớp và mở GUI.
