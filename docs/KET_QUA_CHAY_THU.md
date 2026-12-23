# Kết quả thử trên máy Nguyên

Đã tạo 20 clip thử từ chính 20 video nguồn theo mốc trong ground_truth.json bằng prepare_queries.py. Các clip không tiếng, khoảng 8 FPS, 320×192 hoặc 192×320. Không dùng video truy vấn để huấn luyện K-Means. Bộ thử này chưa kiểm tra truy vấn từ nguồn khác, cắt xén hoặc thay đổi tốc độ.

| Chế độ | Hit@1 | Hit@5 | Precision@5 | Trung bình mỗi truy vấn | Lỗi |
|---|---:|---:|---:|---:|---:|
| K-Means, tối đa 10 ứng viên | 20/20 | 20/20 | 0,20 | 1,78 giây | 0 |
| Quét 20 video | 20/20 | 20/20 | 0,20 | 3,30 giây | 0 |

Hai chế độ đều có sai số tuyệt đối trung bình đầu đoạn 0,34 giây, cuối đoạn 0,85 giây và IoU trung bình 0,846. Thời gian đo sau khi đã tạo cache. Xem [từng lượt](../results/demo/per_query.csv) và [tổng hợp](../results/demo/metrics_summary.json).

84/84 unit test đạt. Đã gọi tìm kiếm qua Tkinter với callback thật trên query_005.mp4, nhận 5 dòng, video_005.mp4 đứng đầu. Cần kiểm tra thêm thao tác mở video bằng trình phát trên máy trình bày.
Cần kiểm tra query_003.mp4. Hệ thống tìm đúng tên nguồn nhưng trả đoạn 48,01–50,02 giây, không giao với mốc tham chiếu 50,32–56,42 giây. Cần đối chiếu frame gốc và clip trước khi kết luận nguyên nhân.

## Trình xem có thanh tua

88/88 test đạt sau khi thêm trình xem. Đã thử mốc 80%, 25%, cuối và đầu trên query_005.mp4, video_005.mp4 và video_003.mp4. Thử mở từ 9,5 giây trên video_005 và 50,3 giây trên video_003. Mốc tua tính theo FPS trung bình nên có thể lệch với video có tốc độ khung hình thay đổi. Tua xa trên 4K có thể mất vài giây. Xem trước không có tiếng, nút Mở ngoài dùng trình phát mặc định.
## Bản tìm kiếm giới hạn thời lượng

Backend gọi bounded_dtw, thử từng vị trí bắt đầu, chỉ xét điểm kết thúc có độ dài bằng 70–130% thời lượng truy vấn. Khi cùng chi phí, ưu tiên thời lượng gần truy vấn hơn rồi mốc kết thúc sớm hơn. Chi phí giữa các cặp frame được tính một lần và lưu O(mn). Với hai chuỗi cùng tốc độ lấy mẫu, việc thử từng cửa sổ tốn đến O(nm²) phép cập nhật. Hàm subsequence_dtw ban đầu vẫn dùng được để đối chiếu.

Trên 20 đoạn cắt, điểm nguồn đúng thấp nhất là 0,905 và điểm nguồn sai cao nhất là 0,822. Điểm tốt nhất khi quét toàn kho cho ba video ngoài lần lượt là 0,709 (xe), 0,741 (lớp học) và 0,728 (rau củ). Ngưỡng thử 0,88 loại cả ba. Bộ này được dùng để chọn và kiểm tra ngưỡng, cần thêm dữ liệu độc lập trước khi kết luận tổng quát.

[40 lượt tìm kiếm](../results/bounded/per_query.csv) đều đúng nguồn ở hạng 1. Trung bình 3,22 giây khi bật và 4,37 giây khi tắt K-Means, có cache và chạy song song tác vụ kiểm thử. Sai số đầu 0,418 giây, cuối 0,676 giây, IoU 0,864. Riêng `query_003` vẫn lệch đoạn (`46,5131–50,9838` giây so với tham chiếu `50,3169–56,4230` giây, IoU `0,067`). Đối chiếu trực tiếp trên `video_003.mp4` cho thấy cửa sổ `93–101` (vẫn nằm trong giới hạn 70–130% thời lượng) có chi phí DTW `0,023972` (điểm `0,976589`), thấp hơn nhẹ so với cửa sổ gần mốc tham chiếu `101–112` (`50,4838–56,4893` giây, chi phí `0,024962`, điểm `0,975646`) do đặc trưng các khung hình kế cận trong cảnh rất giống nhau và DTW cho phép nhiều frame truy vấn dồn vào ít frame nguồn. Giữ nguyên ground truth và xem đây là trường hợp hạn chế minh họa khi demo. Xem [tổng hợp](../results/bounded/metrics_summary.json).

Đã chạy 92 test, thử tua song song query_005 với video_005 và kiểm tra thông báo từ chối cả ba video ngoài trên giao diện. Hai bên phát cùng tỷ lệ tiến độ, không đồng bộ theo từng cặp frame DTW.

## Hai chế độ truy vấn

93/93 unit test đạt. Kiểm tra qua giao diện trên hai video ngoài kho. Ở chế độ tìm gốc (0,88) với K-Means, cả hai không có kết quả. Ở chế độ tương tự (0,70), ocean-waves-15814631.mp4 trả về video_001.mp4 đầu tiên với điểm 0,8021, tổng 2 kết quả khi bật K-Means và 4 khi quét toàn bộ. seagulls-5765527.mp4 không có kết quả ở cả hai cách quét. Ngưỡng tương tự là giá trị thử nghiệm, không đảm bảo cùng chủ đề.
