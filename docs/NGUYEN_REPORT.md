# So khớp frame và định vị đoạn video

Cosine Similarity đo độ tương đồng giữa hai vector bằng tích vô hướng sau khi chuẩn hóa L2. Hàm trả về 0 nếu một vector có độ dài bằng 0. Khoảng cách frame kết hợp 40% khoảng cách Cosine của HSV, 30% khoảng cách Cosine của LBP và 30% khoảng cách Hamming chia cho 64. Các trọng số nằm trong config.py.

## Subsequence DTW

Với m frame truy vấn và n frame nguồn, hàng đầu có chi phí 0 để cho phép bắt đầu ở bất kỳ vị trí nào. Cột đầu ở các hàng tiếp theo có chi phí vô hạn. Mỗi ô cộng khoảng cách frame vào chi phí nhỏ nhất từ ba ô trước. Nếu hòa, chọn chéo, rồi dọc, rồi ngang.

Mỗi ô kế thừa chỉ số bắt đầu từ ô đã chọn. Cách này giữ hai hàng chi phí và chỉ số, cần O(n) bộ nhớ phụ và O(mn) lần tính khoảng cách. Chọn điểm kết thúc sớm nhất có tổng chi phí nhỏ nhất ở hàng cuối. Chia tổng cho m và tính score = 1/(1+cost). Điểm này không phải xác suất.

Backend dùng timestamp thực của frame đầu và cộng 1/SAMPLE_FPS vào timestamp frame cuối, giới hạn bởi thời lượng video. Tìm kiếm xếp theo cost tăng dần, sau đó theo tên video.

## Kiểm tra và giới hạn

20 bài kiểm thử đạt trên dữ liệu giả lập. Bài kiểm tra kết nối Cosine với DTW chỉ giả lập Hamming. Trong một lần đối chiếu riêng, chi phí và hai đầu đoạn khớp đều trùng với truy vết ma trận đầy đủ trên 3.844 cặp chuỗi nhị phân dài 1 đến 5, dùng khoảng cách 0 hoặc 1.

Phần trên mô tả DTW ban đầu. Backend dùng bản giới hạn thời lượng và ngưỡng điểm. Xem [kết quả trên video thật](KET_QUA_CHAY_THU.md). DTW cho phép nhiều frame truy vấn khớp một frame nguồn. Lọc ứng viên có thể bỏ sót video. Backend giữ đặc trưng của toàn kho trong RAM khi tìm kiếm.
