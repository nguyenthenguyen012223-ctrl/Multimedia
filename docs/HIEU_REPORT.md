# Trích xuất đặc trưng hình ảnh trong VideoRetrieval

**Nguyễn Văn Hiếu · Stage 2**

## Vì sao kết hợp ba đặc trưng?

Xét hai ảnh 32×32, mỗi ảnh có một nửa đỏ và một nửa xanh lam. Khi đổi chỗ hai nửa, tỷ lệ từng màu vẫn giữ nguyên. Trong thử nghiệm này, histogram HSV của hai ảnh trùng nhau nhưng pHash khác 4 trên 64 bit. Ví dụ cho thấy cấu trúc không gian có thể giúp phân biệt những ảnh cùng phân bố màu. LBP bổ sung thông tin về hoa văn quanh từng điểm ảnh.

## Phương pháp

**HSV.** Chia ba kênh RGB cho 255 để tính giá trị cực đại M, cực tiểu m và Δ = M − m. Khi đó V = M và S = Δ/M nếu M > 0, ngược lại S = 0. Với Δ = 0, quy ước H = 0. Nếu Δ > 0, lấy 60° nhân với một trong ba biểu thức sau theo kênh đạt cực đại.

| Kênh | Biểu thức |
|---|---|
| R | ((G − B)/Δ) mod 6 |
| G | (B − R)/Δ + 2 |
| B | (R − G)/Δ + 4 |

Mã nguồn tính tỷ số trực tiếp trên số nguyên để giảm số phép chia. Lượng tử hóa thành 8 mức H, 3 mức S và 3 mức V. Mỗi pixel tăng bộ đếm tại vị trí `9h + 3s + v`. Chia 72 bộ đếm cho diện tích ảnh. Ví dụ, màu đỏ thuần nằm ở ô 8.

**LBP.** Tính mức xám Y = (299R + 587G + 114B)/1000. Trong cửa sổ 3×3, xét tám láng giềng theo chiều kim đồng hồ, bắt đầu từ góc trên trái. Mỗi láng giềng i có mức xám ít nhất bằng tâm đóng góp 2ⁱ vào mã. Vùng đồng màu cho mã 255. Bỏ viền ngoài, chuẩn hóa 256 bộ đếm bằng (W−2)(H−2). Nhiễu quanh các vùng gần đồng màu có thể làm đảo nhiều bit.

**pHash.** Thu ảnh về 32×32 theo láng giềng gần nhất rồi chuyển xám. Dùng cơ sở DCT-II trực chuẩn B[k,x] = α(k) cos(π(2x+1)k/64), với α(0) = √(1/32) và α(k) = √(2/32) cho k > 0. Tính trước tám hàng của B, áp dụng theo hai chiều để thu C = B Y Bᵀ. Làm tròn hệ số đến 10 chữ số thập phân để hạn chế sai số ở ảnh đồng màu. Lấy trung vị của 63 hệ số ngoài C[0,0]. Duyệt đủ 64 hệ số theo hàng, ghi 1 nếu lớn hơn trung vị. Chiếu sáng đồng đều thường tác động chủ yếu đến hệ số DC. Cắt ảnh hoặc đổi bố cục có thể làm thay đổi hash.

## Kiểm chứng

12/12 kiểm thử đạt trên Python 3.12.16 (bao gồm ca kiểm tra đồng bộ `describe()` với ảnh lớn hơn `64×64`: `160×120` và `192×128`, kiểm tra đủ 72 chiều HSV, 256 chiều LBP, tổng xấp xỉ 1, pHash 64 bit và khớp giữa `phash(small)` với `phash(image)`). Kết quả pHash khớp với DCT hai chiều tính trực tiếp trên mẫu 32×32. Tăng cả ba kênh thêm 5 trên mẫu 61×35 không gây tràn cho khoảng cách Hamming 0. Các kết quả này chỉ áp dụng cho những mẫu đã thử.

Đã tối ưu gộp bước kiểm tra hợp lệ pixel và tính toán vào cùng một lần duyệt ảnh cho `grayscale` và `hsv_histogram` (giữ nguyên toàn bộ kiểm tra đầu vào và kết quả đặc trưng).

Thử ghép với `frame_distance` và `subsequence_dtw` của nhánh Nguyen tại `a1f2bff`. Chuỗi nguồn gồm ảnh đen, ảnh đỏ–xanh, ảnh hoa văn, ảnh xanh–đỏ và ảnh trắng. Truy vấn gồm ảnh hoa văn và ảnh xanh–đỏ. DTW tìm đúng chỉ số 2 đến 3 tính từ 0, chi phí 0. Khoảng cách của ảnh hoa văn với chính nó bằng 0. Phép thử dùng hàm Hamming tạm đếm từng cặp bit khác nhau vì module của Đức còn trống.

## Thời gian trên ảnh tự tạo

Máy Intel Core i5-11400H, Python 3.12.16. Chạy mỗi hàm một lần để khởi động rồi đo 7 lượt bằng `perf_counter`. Đơn vị là ms/frame. Cột tổng lấy trung vị thời gian chạy cả ba hàm liên tiếp. Không tính tạo ảnh, giải mã video, lập chỉ mục hay DTW.

| Kích thước | HSV | LBP | pHash | Tổng |
|---|---:|---:|---:|---:|
| 160×90 | 14,59 | 8,01 | 3,16 | 25,54 |
| 320×180 | 61,89 | 35,47 | 10,59 | 112,85 |
| 640×360 | 242,11 | 145,61 | 37,84 | 429,86 |

HSV chiếm nhiều thời gian nhất. Ở 2 FPS, mỗi frame cách nhau 500 ms. Với ảnh 640×360, riêng ba hàm đã dùng gần 86% khoảng này. Cần đo toàn bộ quy trình trên video thật trước khi kết luận về tốc độ. HSV và LBP duyệt O(W×H) pixel. pHash cũng kiểm tra toàn bộ đầu vào trước khi resize, còn chi phí DCT cố định. LBP cần thêm O(W×H) bộ nhớ cho ảnh xám.

## Thời gian đo trên frame Full HD và 4K thật

Đo bổ sung trên máy Windows (AMD64 Family 25 Model 33 Stepping 2, Python 3.12.16, sau khi tối ưu duyệt một lượt cho `grayscale`/`hsv_histogram`, không tính giải mã OpenCV hay chuyển `frame.tolist()`). Cả hai cách đều cho ba đặc trưng HSV, LBP và pHash trùng khớp tuyệt đối (`exact_match=True`):

| Khung đầu | Lấy mẫu 64×64 từ bộ đệm rồi tính 3 đặc trưng (trung vị 5 lượt) | `resize(pixels, 64, 64)` + HSV/LBP ảnh nhỏ + `phash(pixels)` trên list gốc (trung vị 3 lượt) |
|---|---:|---:|
| `video_005.mp4` (1920×1080, Full HD) | 8,18 ms | 598,73 ms |
| `video_002.mp4` (3840×2160, 4K) | 8,25 ms | 2.342,73 ms |

Trên ảnh lớn (Full HD / 4K), chi phí chủ yếu nằm ở việc duyệt toàn bộ ma trận `list` gốc để kiểm tra từng pixel trong `resize` và `phash(pixels)`. Trong pipeline tích hợp của `retrieval.py`, việc lấy mẫu 64×64 trực tiếp từ bộ đệm giải mã giúp giữ thời gian trích xuất ba đặc trưng ở mức ~8,2 ms/frame ngay cả với video 4K.

**Tài liệu đối chiếu** gồm bài 8 về tìm kiếm ảnh (trang 15, 23, 44), bài 9 về chọn frame đại diện (trang 29–31) và [quy ước Stage 2 của nhóm](../HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md). Số liệu độ chính xác toàn bộ 20 video xem trong [KET_QUA_CHAY_THU.md](KET_QUA_CHAY_THU.md).
