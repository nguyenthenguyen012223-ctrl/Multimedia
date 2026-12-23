# BÁO CÁO KẾT QUẢ THỰC HIỆN NHIỆM VỤ – TÂN

## 1. Thông tin chung

- Học phần: Đa phương tiện.
- Dự án: VideoRetrieval.
- Thành viên thực hiện: Nguyễn Tài Tân.
- Nhánh phát triển: feature/video-preprocessing.
- Phạm vi nhiệm vụ: Dataset, Video Preprocessing và thực nghiệm.

## 2. Mục tiêu nhiệm vụ

Xây dựng quy trình chuẩn bị dữ liệu và tiền xử lý video nhằm
chuyển video đầu vào thành chuỗi khung hình và tập khung hình
đại diện phục vụ trích xuất đặc trưng, lập chỉ mục và truy hồi.

Các nhiệm vụ chính gồm:

- Thu thập và tổ chức bộ dữ liệu video.
- Xây dựng Dataset Manifest và Ground Truth.
- Trích xuất khung hình theo tần suất lấy mẫu.
- Phát hiện ranh giới chuyển cảnh.
- Lựa chọn khung hình đại diện.
- Kiểm thử và đánh giá kết quả tiền xử lý.
- Tổng hợp kết quả thực nghiệm của hệ thống tích hợp.

## 3. Xây dựng bộ dữ liệu

Bộ dữ liệu gồm 20 video nguồn, được tổ chức tại thư mục
database/videos/.

Hệ thống sử dụng 20 video truy vấn có thời lượng từ 5 đến
10 giây, được xác định dựa trên các đoạn cắt của video nguồn.

### 3.1. Dataset Manifest

File data/dataset_manifest.json lưu trữ:

- Mã video.
- Đường dẫn video.
- Chủ đề video.
- URL nguồn.
- Thông tin giấy phép.
- Tần suất khung hình.
- Tổng số khung hình.
- Kích thước video.
- Thời lượng video.

Các thông tin nguồn và giấy phép chưa đủ căn cứ xác minh
được ghi nhận để tiếp tục đối chiếu trước khi demo.

### 3.2. Ground Truth

File data/ground_truth.json lưu thông tin tham chiếu:

- Tên video truy vấn.
- Tên video nguồn tương ứng.
- Thời điểm bắt đầu thực tế.
- Thời điểm kết thúc thực tế.

Ground Truth được sử dụng để đánh giá kết quả truy hồi,
không được sử dụng để lựa chọn video ứng viên hoặc tính
điểm tương đồng.

## 4. Video Utilities

File triển khai: utils/video_utils.py.

Các chức năng:

- video_metadata(path): đọc thông tin metadata.
- video_duration(path): xác định thời lượng video.
- list_videos(directory): liệt kê các video được hỗ trợ.

Thời lượng video được xác định theo công thức:

Duration = Frame Count / FPS.

Module đồng thời kiểm tra đường dẫn, khả năng đọc video
và tính hợp lệ của metadata.

## 5. Thuật toán Frame Extraction

File triển khai: algorithms/frame_extraction.py.

### 5.1. Mục đích

Giảm số lượng khung hình cần xử lý trong khi vẫn duy trì
chuỗi thông tin hình ảnh theo thời gian.

### 5.2. Phương pháp thực hiện

- Đọc video bằng OpenCV VideoCapture.
- Xác định FPS gốc của video.
- Lấy mẫu theo tần suất mặc định 2 FPS.
- Chọn khung hình gần nhất với từng mốc lấy mẫu.
- Tính timestamp từ chỉ số khung hình gốc và FPS.
- Trả về dữ liệu dưới dạng iterator.

Công thức tính thời gian:

Timestamp = Frame Index / Original FPS.

Mỗi khung hình đầu ra chứa frame_index, timestamp và
ma trận pixel BGR.

### 5.3. Độ phức tạp

Quá trình đọc video có độ phức tạp tuyến tính theo số
khung hình gốc, chưa tính chi phí xử lý pixel.

Sử dụng iterator giúp tránh lưu toàn bộ pixel của video
trong bộ nhớ cùng một lúc.

Bản tích hợp bổ sung tham số output_size để lấy mẫu
không gian ảnh và giảm chi phí chuyển đổi pixel.

## 6. Thuật toán Shot Boundary Detection

File triển khai: algorithms/shot_detection.py.

### 6.1. Mục đích

Phân chia video thành các cảnh thông qua sự thay đổi
đặc trưng hình ảnh giữa những khung hình liên tiếp.

### 6.2. Phương pháp thực hiện

Chuyển ảnh BGR sang ảnh mức xám theo công thức:

Gray = 0.299R + 0.587G + 0.114B.

Xây dựng histogram mức xám gồm 32 bin.

Chuẩn hóa histogram bằng cách chia số pixel trong mỗi
bin cho tổng số pixel của ảnh.

Khoảng cách giữa hai histogram được tính theo công thức:

D(H1,H2) = 0.5 × tổng |H1[i] - H2[i]|.

Nếu khoảng cách lớn hơn ngưỡng 0.5, khung hình hiện tại
được xác định là điểm bắt đầu một cảnh mới.

### 6.3. Độ phức tạp

Với n khung hình, mỗi khung hình có p pixel:

- Tính histogram: O(n × p).
- So sánh histogram: O(n × 32).

Do số bin cố định, quá trình so sánh histogram có
độ phức tạp tuyến tính theo số khung hình.

## 7. Thuật toán Keyframe Extraction

File triển khai: algorithms/keyframe_extraction.py.

### 7.1. Mục đích

Lựa chọn một khung hình đại diện cho mỗi cảnh nhằm
giảm số lượng đặc trưng dùng khi lập chỉ mục.

### 7.2. Phương pháp thực hiện

- Xác định các khung hình thuộc từng cảnh.
- Tính histogram trung bình của cảnh.
- Tính khoảng cách L1 từ histogram từng frame đến
  histogram trung bình.
- Chọn frame có khoảng cách nhỏ nhất.
- Nếu khoảng cách bằng nhau, ưu tiên frame xuất hiện sớm.

Công thức histogram trung bình:

H_mean[j] = (1/m) × tổng H_i[j].

Trong đó m là số khung hình thuộc cảnh.

Khoảng cách L1:

D(H_i,H_mean) = tổng |H_i[j] - H_mean[j]|.

### 7.3. Độ phức tạp

Độ phức tạp là O(n × 32), tương đương O(n) khi số
bin histogram cố định.

Keyframe được sử dụng cho bước lập chỉ mục K-Means.
Subsequence DTW vẫn sử dụng toàn bộ chuỗi khung hình
lấy mẫu đều để duy trì thông tin thời gian.

## 8. Kiểm thử đơn vị

File kiểm thử: tests/test_tan_preprocessing.py.

| Module | Tổng số test | Thành công |
|---|---:|---:|
| Video Utilities | 4 | 4 |
| Frame Extraction | 5 | 5 |
| Shot Boundary Detection | 12 | 12 |
| Keyframe Extraction | 10 | 10 |
| Preprocessing Pipeline | 1 | 1 |
| Tổng cộng | 32 | 32 |

Kết quả: 32/32 trường hợp kiểm thử thành công.

File nhật ký: results/tan_unit_tests.txt.

Unit test xác nhận các chức năng trong phạm vi những
trường hợp được kiểm tra, bao gồm dữ liệu mẫu và
VideoCapture mô phỏng.

## 9. Kết quả thực nghiệm tiền xử lý

| Chỉ tiêu | Kết quả |
|---|---:|
| Tổng số video | 20 |
| Video thành công | 20 |
| Video thất bại | 0 |
| Tổng frame lấy mẫu | 1624 |
| Tổng số cảnh | 25 |
| Tổng keyframe | 25 |
| Số frame giảm khi chọn keyframe | 1599 |
| Tỷ lệ giảm | 98.46% |
| Tổng thời gian xử lý | 2471.48 giây |

Công thức tính tỷ lệ giảm:

Reduction = (1 - 25/1624) × 100% = 98.46%.

Kết quả cho thấy quy trình tiền xử lý đã xử lý thành
công toàn bộ 20 video nguồn.

Từ 1624 khung hình lấy mẫu, hệ thống phát hiện 25 cảnh
và lựa chọn 25 khung hình đại diện.

Tỷ lệ 98.46% phản ánh mức giảm số khung hình phục vụ
lập chỉ mục, không phải tỷ lệ tăng tốc toàn hệ thống.

Số liệu được lưu tại results/tan_preprocessing.csv và
phản ánh lần chạy tiền xử lý ban đầu trước khi có các
tối ưu của bản backend tích hợp.

## 10. Kết quả đánh giá hệ thống tích hợp

Phần Evaluation và thực nghiệm hệ thống tích hợp do
Nguyên triển khai, dựa trên bộ dữ liệu và Ground Truth
đã được chuẩn bị.

Tân tổng hợp kết quả thực nghiệm phiên bản Bounded DTW
để phục vụ báo cáo chung.

| Chỉ số | Indexed Search | Full Scan |
|---|---:|---:|
| Số truy vấn | 20 | 20 |
| Hit@1 | 100% | 100% |
| Hit@5 | 100% | 100% |
| Precision@5 | 20% | 20% |
| Start MAE | 0.418 giây | 0.418 giây |
| End MAE | 0.676 giây | 0.676 giây |
| Temporal IoU | 86.36% | 86.36% |
| Thời gian truy vấn trung bình | 3.220 giây | 4.369 giây |
| Số truy vấn lỗi | 0 | 0 |

Mức giảm thời gian truy vấn:

(4.369 - 3.220) / 4.369 × 100% ≈ 26.3%.

Cả hai phương pháp tìm đúng video nguồn trên 20
truy vấn thử nghiệm. Phương pháp sử dụng K-Means có
thời gian truy vấn trung bình thấp hơn trong lần đo.

Precision@5 bằng 20% do mỗi truy vấn có một video
nguồn đúng và sử dụng mẫu số cố định là 5.

Điều kiện thực nghiệm:

- Tập truy vấn được cắt từ chính tập video nguồn.
- Cache được tái sử dụng và làm nóng trước khi đo.
- K-Means sử dụng tối đa 10 ứng viên.
- Các số liệu được ghi nhận trên máy Nguyên.
- Kết quả không đại diện cho mọi bộ dữ liệu video.

Riêng query_003.mp4 tìm đúng nguồn nhưng có IoU chỉ
khoảng 6.73%, thể hiện hạn chế về định vị thời gian.

Nguồn kết quả:

- results/bounded/metrics_summary.json.
- results/bounded/per_query.csv.
- docs/KET_QUA_CHAY_THU.md.

## 11. Hạn chế

- Quy mô bộ dữ liệu còn nhỏ.
- Histogram mức xám chưa phản ánh đầy đủ thông tin
  màu sắc và cấu trúc không gian.
- Lấy mẫu 2 FPS có thể bỏ qua các cảnh ngắn.
- Một keyframe có thể chưa đại diện đầy đủ cảnh dài.
- Timestamp có thể sai lệch trên video có FPS thay đổi.
- Chưa đánh giá độ chính xác phát hiện chuyển cảnh
  bằng dữ liệu gán nhãn thủ công.
- Cần hoàn tất xác minh các thông tin nguồn và giấy
  phép còn thiếu trong dataset.

## 12. Kết luận

Đã hoàn thành các module tiền xử lý video, xây dựng
dữ liệu tham chiếu, thực hiện kiểm thử và đo kết quả
trên 20 video nguồn.

Các module đã được tích hợp vào hệ thống VideoRetrieval,
tạo đầu vào cho quá trình trích xuất đặc trưng, lập
chỉ mục và truy hồi.

Kết quả thực nghiệm tích hợp cho thấy hệ thống có
khả năng tìm kiếm và định vị đoạn video trên bộ dữ
liệu thử nghiệm đã xây dựng.