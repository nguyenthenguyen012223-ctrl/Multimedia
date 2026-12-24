# BÀN GIAO GIAI ĐOẠN 1 – TÂN

## 1. Thông tin chung

- Dự án: VideoRetrieval.
- Học phần: Đa phương tiện.
- Thành viên thực hiện: Tân.
- Nhánh GitHub: feature/video-preprocessing.
- Phạm vi bàn giao: Stage 0 – Dataset và Stage 1 – Video Preprocessing.

## 2. Các công việc đã triển khai

- Chuẩn bị môi trường Python và OpenCV.
- Thu thập 20 video nguồn.
- Tạo 20 video truy vấn.
- Xây dựng Dataset Manifest.
- Xây dựng Ground Truth.
- Xây dựng module Video Utilities.
- Xây dựng thuật toán Frame Extraction.
- Xây dựng thuật toán Shot Boundary Detection.
- Xây dựng thuật toán Keyframe Extraction.
- Xây dựng bộ Unit Test cho các module tiền xử lý.
- Kiểm thử pipeline trên toàn bộ dataset.
- Thống kê và xuất kết quả tiền xử lý.

## 3. Danh sách file bàn giao

| File | Chức năng |
|---|---|
| data/dataset_manifest.json | Thông tin metadata của dataset |
| data/ground_truth.json | Đáp án chuẩn của các video truy vấn |
| utils/video_utils.py | Đọc metadata, thời lượng và danh sách video |
| algorithms/frame_extraction.py | Trích xuất khung hình theo tần suất lấy mẫu |
| algorithms/shot_detection.py | Phát hiện ranh giới chuyển cảnh |
| algorithms/keyframe_extraction.py | Lựa chọn khung hình đại diện |
| tests/test_tan_preprocessing.py | Bộ kiểm thử tự động |
| results/tan_preprocessing.csv | Kết quả tiền xử lý dataset |
| results/tan_unit_tests.txt | Nhật ký kiểm thử |
| docs/TAN_PROGRESS.md | Nhật ký tiến độ thực hiện |
| docs/TAN_HANDOVER.md | Tài liệu bàn giao và tích hợp |

## 4. API tích hợp

### 4.1. Video Utilities

Hàm: video_duration(path)

- Đầu vào: Đường dẫn video.
- Đầu ra: Thời lượng video tính bằng giây.

Hàm: video_metadata(path)

- Đầu vào: Đường dẫn video.
- Đầu ra: Dictionary chứa FPS, tổng số frame, chiều rộng, chiều cao và thời lượng video.

Hàm: list_videos(directory)

- Đầu vào: Đường dẫn thư mục.
- Đầu ra: Danh sách đường dẫn video.

### 4.2. Frame Extraction

extract_frames(path, sample_fps=2, *, output_size=None)
- Đầu vào: Đường dẫn video và tần suất lấy mẫu.
- Tần suất mặc định: 2 FPS.
- Đầu ra: Iterator chứa các dictionary với ba trường:
  - frame_index: Chỉ số khung hình trong video gốc.
  - timestamp: Thời điểm xuất hiện khung hình, tính bằng giây.
  - pixels: Ma trận pixel BGR dưới dạng list Python.

### 4.3. Shot Boundary Detection

Hàm: gray_histogram(pixels)

- Đầu vào: Ma trận pixel BGR.
- Đầu ra: Histogram mức xám gồm 32 bin, được chuẩn hóa L1.

Hàm: detect_shots(histograms, threshold=0.5)

- Đầu vào: Danh sách histogram và ngưỡng phát hiện chuyển cảnh.
- Ngưỡng mặc định: 0.5.
- Đầu ra: Danh sách chỉ số bắt đầu các cảnh trong chuỗi frame lấy mẫu.

### 4.4. Keyframe Extraction

Hàm: select_keyframes(histograms, boundaries)

- Đầu vào: Danh sách histogram và ranh giới các cảnh.
- Đầu ra: Danh sách chỉ số keyframe trong chuỗi frame lấy mẫu.
- Phương pháp: Lựa chọn frame có khoảng cách L1 nhỏ nhất so với histogram trung bình của cảnh.
- Nếu nhiều frame có khoảng cách bằng nhau, ưu tiên frame xuất hiện sớm nhất.

## 5. Quy ước tích hợp hệ thống

- Pixel sử dụng định dạng BGR dưới dạng list Python.
- Tần suất lấy mẫu mặc định là 2 FPS.
- Timestamp được tính bằng giây.
- Histogram mức xám gồm 32 bin và được chuẩn hóa L1.
- Ngưỡng phát hiện chuyển cảnh mặc định là 0.5.
- Boundary và keyframe index là chỉ số trong chuỗi frame lấy mẫu, không phải chỉ số frame gốc.
- Keyframe được sử dụng để phục vụ K-Means Index.
- Subsequence DTW sử dụng toàn bộ chuỗi frame lấy mẫu đều.
- OpenCV chỉ được sử dụng để đọc video và thực hiện các thao tác đầu vào phù hợp với quy định của nhóm.
- Không sử dụng trực tiếp NumPy, SciPy, Scikit-learn hoặc Pillow để thay thế các thuật toán tự xây dựng.

## 6. Dataset

- Tổng số video nguồn: 20.
- Tổng số video truy vấn: 20.
- Thời lượng video truy vấn: khoảng 5–10 giây.
- Thư mục video nguồn: database/videos/.
- Thư mục video truy vấn: data/queries/.
- Manifest: data/dataset_manifest.json.
- Ground Truth: data/ground_truth.json.
- Link Google Drive: [Điền link Drive thực tế].
- Nguồn và giấy phép video: Cần hoàn thiện thông tin category, source_url và license trong manifest trước khi bàn giao dataset chính thức.

Các thành viên cần đặt video vào đúng cấu trúc thư mục đã thống nhất để bảo đảm tương thích với backend.

## 7. Kết quả Unit Test

Lệnh kiểm thử:

`python -m unittest discover -s tests -p "test_tan_preprocessing.py" -v`

| Module | Tổng số test | Thành công | Thất bại |
|---|---:|---:|---:|
| Video Utilities | 4 | 4 | 0 |
| Frame Extraction | 5 | 5 | 0 |
| Shot Boundary Detection | 12 | 12 | 0 |
| Keyframe Extraction | 10 | 10 | 0 |
| Preprocessing Pipeline | 1 | 1 | 0 |
| Tổng cộng | 32 | 32 | 0 |

- Tỷ lệ kiểm thử thành công: 100%.
- Thời gian của lần kiểm thử gần nhất: 0.021 giây.
- Trạng thái: OK.
- File nhật ký: results/tan_unit_tests.txt.

Toàn bộ 32 trường hợp kiểm thử đều thành công, xác nhận các module đáp ứng những yêu cầu chức năng đã được kiểm tra.

## 8. Kết quả tiền xử lý trên dataset thực tế

| Chỉ tiêu | Kết quả |
|---|---:|
| Tổng số video kiểm thử | 20 |
| Số video xử lý thành công | 20 |
| Số video xử lý thất bại | 0 |
| Tỷ lệ xử lý thành công | 100% |
| Tổng số frame lấy mẫu | 1.624 |
| Tổng số cảnh phát hiện | 25 |
| Tổng số keyframe | 25 |
| Số frame được giảm | 1.599 |
| Tỷ lệ giảm số frame | 98,46% |
| Tổng thời gian xử lý | 2.471,48 giây |
| Thời gian trung bình mỗi video | 123,57 giây |

File kết quả: results/tan_preprocessing.csv.

### Nhận xét

Pipeline tiền xử lý đã hoạt động thành công trên toàn bộ 20 video nguồn. Từ 1.624 frame lấy mẫu, thuật toán phát hiện 25 cảnh và lựa chọn 25 keyframe đại diện.

Việc lựa chọn keyframe giúp giảm 98,46% số frame cần xem xét khi lập chỉ mục, qua đó tạo điều kiện giảm khối lượng dữ liệu và chi phí tính toán của K-Means Index.

Kết quả trên chưa khẳng định độ chính xác truy hồi video hoặc mức cải thiện thời gian tìm kiếm của toàn hệ thống. Các chỉ tiêu này sẽ được đánh giá ở Stage 6.

## 9. Hạn chế

- Timestamp được tính dựa trên FPS và chỉ số frame, phù hợp với video có tốc độ khung hình cố định.
- Histogram mức xám có thể bỏ sót những cảnh có phân bố độ sáng tương tự nhau.
- Tần suất lấy mẫu 2 FPS có thể bỏ sót các cảnh xuất hiện trong thời gian ngắn.
- Việc lựa chọn một keyframe cho mỗi cảnh có thể làm mất một số thông tin trong các cảnh dài.
- Video có độ phân giải cao và quá trình chuyển đổi pixel sang list Python có thể làm tăng chi phí xử lý.
- Chưa thực hiện đánh giá độ chính xác phát hiện chuyển cảnh bằng dữ liệu gán nhãn thủ công.
- Hệ thống đã được Nguyên tích hợp và thực nghiệm end-to-end trên 20 video truy vấn.
- Quy mô bộ dữ liệu còn nhỏ, chưa đủ để đánh giá khả năng truy hồi trên các nguồn video khác.
- Một số truy vấn vẫn có sai số định vị thời gian lớn.
## 10. Nội dung bàn giao cho các thành viên

### Nguyên – Backend và tích hợp

- Tích hợp video_duration().
- Tích hợp extract_frames().
- Tích hợp gray_histogram().
- Tích hợp detect_shots().
- Tích hợp select_keyframes().
- Sử dụng chuỗi frame lấy mẫu đều cho Subsequence DTW.

### Hiếu – Trích xuất đặc trưng

- Sử dụng pixel BGR từ Frame Extraction.
- Kết hợp với HSV Histogram, LBP và pHash.
- Tham khảo kết quả tiền xử lý để tổng hợp báo cáo.

### Đức – K-Means Index và GUI

- Sử dụng keyframe đại diện để xây dựng dữ liệu lập chỉ mục.
- Sử dụng dataset và video truy vấn để kiểm thử hệ thống sau tích hợp.

## 11. Kết quả tích hợp và thực nghiệm

Các module tiền xử lý đã được tích hợp vào backend.

Nguyên đã triển khai evaluation.py và thực hiện
thực nghiệm so sánh Indexed Search với Full Scan.

| Chỉ số | Indexed | Full Scan |
|---|---:|---:|
| Hit@1 | 100% | 100% |
| Hit@5 | 100% | 100% |
| Precision@5 | 20% | 20% |
| Start MAE | 0.418s | 0.418s |
| End MAE | 0.676s | 0.676s |
| IoU | 86.36% | 86.36% |
| Query Time | 3.220s | 4.369s |

Kết quả thực nghiệm được tổng hợp từ
results/bounded/metrics_summary.json.

Thời gian truy vấn trung bình giảm khoảng 26.3%
trong điều kiện thực nghiệm có tái sử dụng cache.

## 12. Hướng dẫn kiểm thử và chạy hệ thống

Cài đặt thư viện:

    python -m pip install -r requirements.txt

Kiểm thử tiền xử lý:

    python -m unittest discover -s tests -p "test_tan_preprocessing.py" -v

Kiểm thử toàn hệ thống:

    python -m unittest discover -s tests -p "test_*.py" -v

Nếu chưa có các video truy vấn thử nghiệm:

    python prepare_queries.py

Xây dựng chỉ mục:

    python main.py --build-index --video-dir database/videos

Khởi động giao diện:

    python main.py --gui

Chạy đánh giá:

    python evaluation.py --output results/local

## 13. Trạng thái bàn giao cuối cùng

- Stage 0: Đã chuẩn bị dataset và Ground Truth.
  Các thông tin nguồn, giấy phép và quyền truy cập
  Drive còn thiếu cần tiếp tục xác minh.
- Stage 1: Hoàn thành đầy đủ các module tiền xử lý.
- Unit Test: 32/32 trường hợp thành công.
- Stage 6: Evaluation và thực nghiệm tích hợp đã
  được Nguyên thực hiện.
- Báo cáo cá nhân: Hoàn thành.
- Backend Integration: Hoàn thành.
- PR giai đoạn tiền xử lý: Đã merge vào main.

## 14. Danh sách bàn giao cuối cùng

- utils/video_utils.py
- algorithms/frame_extraction.py
- algorithms/shot_detection.py
- algorithms/keyframe_extraction.py
- data/dataset_manifest.json
- data/ground_truth.json
- tests/test_tan_preprocessing.py
- results/tan_preprocessing.csv
- results/tan_unit_tests.txt
- docs/TAN_PROGRESS.md
- docs/TAN_REPORT.md
- docs/TAN_HANDOVER.md