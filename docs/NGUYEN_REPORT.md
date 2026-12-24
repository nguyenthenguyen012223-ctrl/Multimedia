# So khớp frame và định vị đoạn video

Cosine Similarity đo độ tương đồng giữa hai vector bằng tích vô hướng sau khi chuẩn hóa L2. Hàm trả về 0 nếu một vector có độ dài bằng 0. Khoảng cách frame kết hợp 40% khoảng cách Cosine của HSV, 30% khoảng cách Cosine của LBP và 30% khoảng cách Hamming chia cho 64. Các trọng số nằm trong config.py.

## Subsequence DTW

Với m frame truy vấn và n frame nguồn, hàng đầu có chi phí 0 để cho phép bắt đầu ở bất kỳ vị trí nào. Cột đầu ở các hàng tiếp theo có chi phí vô hạn. Mỗi ô cộng khoảng cách frame vào chi phí nhỏ nhất từ ba ô trước. Nếu hòa, chọn chéo, rồi dọc, rồi ngang.

Mỗi ô kế thừa chỉ số bắt đầu từ ô đã chọn. Cách này giữ hai hàng chi phí và chỉ số, cần O(n) bộ nhớ phụ và O(mn) lần tính khoảng cách. Chọn điểm kết thúc sớm nhất có tổng chi phí nhỏ nhất ở hàng cuối. Chia tổng cho m và tính score = 1/(1+cost). Điểm này không phải xác suất.

Backend dùng timestamp thực của frame đầu và cộng 1/SAMPLE_FPS vào timestamp frame cuối, giới hạn bởi thời lượng video. Tìm kiếm xếp theo cost tăng dần, sau đó theo tên video.

## Kiểm tra và giới hạn

20 bài kiểm thử đạt trên dữ liệu giả lập. Bài kiểm tra kết nối Cosine với DTW chỉ giả lập Hamming. Trong một lần đối chiếu riêng, chi phí và hai đầu đoạn khớp đều trùng với truy vết ma trận đầy đủ trên 3.844 cặp chuỗi nhị phân dài 1 đến 5, dùng khoảng cách 0 hoặc 1.

Phần trên mô tả DTW ban đầu. Backend dùng bản giới hạn thời lượng (`bounded_dtw`, `70–130%` thời lượng truy vấn) và ngưỡng điểm theo chế độ tìm kiếm. Xem [kết quả trên video thật](KET_QUA_CHAY_THU.md). DTW cho phép nhiều frame truy vấn dồn vào một frame nguồn; lọc ứng viên có thể bỏ sót video; backend giữ đặc trưng của toàn kho trong RAM khi tìm kiếm.

### Hạn chế định vị trên trường hợp `query_003.mp4`

Trên `video_003.mp4` (mốc tham chiếu `50,3169–56,4230` giây), cả hai chế độ bật và tắt K-Means đều xếp đúng `video_003.mp4` ở hạng 1 nhưng chọn cửa sổ chỉ số `93–101` (`46,5131–50,9838` giây, `IoU = 0,0673`), lệch so với cửa sổ gần mốc tham chiếu nhất `101–112` (`50,4838–56,4893` giây). Đối chiếu trực tiếp cho thấy cửa sổ lệch vẫn nằm trong biên độ dài `70–130%` và đạt chi phí DTW thấp hơn một chút (`0,023972`, điểm `0,976589`) so với cửa sổ gần mốc tham chiếu (`0,024962`, điểm `0,975646`) do nhiều khung hình trong cảnh lặp lại tương đồng về màu/kết cấu và DTW cho phép nén nhiều frame truy vấn vào ít frame nguồn. Mốc tham chiếu được giữ nguyên; mọi ràng buộc bổ sung (như giới hạn số frame dồn liên tiếp hoặc phạt độ lệch thời lượng) cần được đánh giá trên tập truy vấn độc lập để tránh tối ưu hóa cục bộ trên bộ thử 20 clip.
