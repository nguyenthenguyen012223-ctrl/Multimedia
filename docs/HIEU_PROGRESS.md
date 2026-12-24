# Nguyễn Văn Hiếu — Kế hoạch trích xuất đặc trưng hình ảnh

**Nhánh** `feature/visual-features` · **Phạm vi** Stage 2, công đoạn 4–6 · **Dự kiến** 8–11 giờ

- [x] Đối chiếu bài giảng với [hướng dẫn của nhóm](../HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md) và xác định đầu ra.
- [x] Viết bốn module và chạy 12 kiểm thử độc lập (gồm kiểm tra đồng bộ `describe()` trên ảnh lớn hơn `64×64`), tất cả đều đạt.
- [x] Đo thời gian ảnh tự tạo và frame Full HD / 4K thật, tối ưu duyệt một lượt cho `grayscale` và `hsv_histogram`. Xem [kết quả](HIEU_REPORT.md).
- [x] Kiểm tra video thật với Hamming, chỉ mục và backend đầy đủ (đồng bộ `64×64` cho HSV/LBP và `32×32` cho pHash).
- [ ] Tổng hợp báo cáo Word và slide sau khi nhận đủ kết quả và ảnh GUI của nhóm.

## Đầu vào và đầu ra

Tân cung cấp từng frame dưới dạng `pixels[y][x] = [B, G, R]`, mỗi kênh là số nguyên 0–255. Dùng cùng ba hàm cho video nguồn và đoạn truy vấn. Giữ nguyên `frame_index` và `timestamp` tính bằng giây.

| Hàm | Kết quả | Dùng ở đâu |
|---|---|---|
| `hsv_histogram(pixels)` | `hsv`, danh sách 72 số thực | Phân bố màu |
| `lbp_histogram(pixels)` | `lbp`, danh sách 256 số thực | Hoa văn cục bộ |
| `phash(pixels)` | `phash`, chuỗi 64 ký tự 0/1 | So sánh cấu trúc ảnh bằng khoảng cách Hamming |

Đức dùng HSV và LBP của keyframe để lập chỉ mục, chuẩn hóa L2 từng khối rồi nối thành 328 chiều. Nguyên dùng cả ba đặc trưng trên chuỗi lấy mẫu đều 2 FPS cho DTW. Chỉ lưu đặc trưng sau khi xử lý mỗi frame để tránh giữ cả video trong RAM.

## Ngày 1 — Làm và kiểm tra từng phần

Dùng Python thuần và `math`. OpenCV chỉ phục vụ đọc video, metadata và tách frame. Không dùng NumPy, SciPy, sklearn, Pillow hay hàm xử lý ảnh có sẵn.

1. **Tiện ích ảnh (1–1,5 giờ)** — `utils/image_utils.py`. Kiểm tra ảnh rỗng, hàng lệch độ dài và kênh ngoài miền. Resize theo láng giềng gần nhất bằng tọa độ nguồn `(x*W//w, y*H//h)`. Tính mức xám bằng `0.299R + 0.587G + 0.114B`. Chuyển BGR sang HSV bằng max, min và hiệu hai giá trị. Đặt H bằng 0 khi các kênh bằng nhau và S bằng 0 khi max bằng 0.
2. **Màu sắc (1 giờ)** — `algorithms/hsv_histogram.py`. Chia H thành 8 khoảng 45°, S và V thành 3 khoảng mỗi kênh. Chặn chỉ số S, V ở 2 khi giá trị bằng 1. Đếm vào ô `(h*3+s)*3+v`, chia từng ô cho tổng số pixel.
3. **Hoa văn (1–1,5 giờ)** — `algorithms/lbp.py`. Bỏ viền một pixel. Từ góc trên trái đi theo chiều kim đồng hồ, cộng `1 << i` khi láng giềng thứ i có mức xám lớn hơn hoặc bằng tâm. Chia số đếm cho `(W-2)*(H-2)`. Báo lỗi nếu một cạnh dưới 3 pixel.
4. **Dấu vân tay ảnh (2–3 giờ)** — `algorithms/phash.py`. Resize 32×32 rồi chuyển xám. Tự viết DCT-II hai chiều, tính theo hàng rồi cột và tái sử dụng bảng cosine. Lấy khối tần số thấp 8×8. Bỏ hệ số DC ở góc trên trái khi tìm trung vị của 63 hệ số AC. Duyệt đủ 64 hệ số theo từng hàng, ghi 1 khi lớn hơn trung vị, còn lại ghi 0.
5. **Kiểm thử và đo tốc độ (1–1,5 giờ)** — Tạo `tests/test_visual_features.py`. Chạy `python -m unittest discover -s tests -p "test_visual_features.py" -v` từ thư mục gốc. Dùng `time.perf_counter()` đo riêng từng hàm, ghi kích thước ảnh, số lần chạy, cấu hình máy và thời gian trung vị mỗi frame.

### Các ca kiểm thử

| Dữ liệu tự tạo | Kết quả cần kiểm tra |
|---|---|
| Ảnh đỏ 3×3, mỗi pixel là `[0,0,255]` | HSV bằng (0°, 1, 1), ô 8 bằng 1. LBP có ô 255 bằng 1 vì cả 8 láng giềng bằng tâm. |
| Ảnh 3×3 có tâm xám 100, góc trên trái 150, còn lại 0 | Chỉ bit 0 bật, ô LBP số 1 bằng 1. |
| Ảnh đen 32×32 | Ô HSV số 0 bằng 1. DCT toàn 0 nên pHash là 64 số 0. |
| Hai ảnh chia đôi đỏ và xanh, hoán đổi trái phải | HSV giống nhau. So sánh pHash để minh họa thông tin vị trí mà histogram bỏ qua. |
| Ảnh có hoa văn, bản tăng sáng nhẹ và ảnh khác | Chạy lặp lại để kiểm tra tính ổn định. Ghi khoảng cách Hamming thực đo, không đặt trước ngưỡng khi chưa có dữ liệu. |

Các giá trị trong bảng là kỳ vọng tính tay. Bộ test kiểm tra thêm hai histogram không âm, đúng chiều và có tổng xấp xỉ 1, hash đúng độ dài và chỉ chứa 0 hoặc 1.

## Ngày 2 — Tích hợp và báo cáo (2–2,5 giờ)

- [ ] Cùng Tân kiểm tra một frame thật. Cùng Đức và Nguyên xác nhận cùng frame cho khoảng cách 0 trong sai số số thực, sau đó chạy thử một đoạn truy vấn có vị trí đã biết.
- [x] Ghi công thức, ví dụ và giới hạn vào [báo cáo cá nhân](HIEU_REPORT.md). Ghi API, ví dụ gọi, lệnh test, kết quả đo và việc còn thiếu vào [bàn giao](HIEU_HANDOVER.md).
- [ ] Kiểm tra `git diff --check`, đẩy nhánh và mở PR để Nguyên duyệt khi phần mã đã qua kiểm thử.
- [ ] Nhận bảng thực nghiệm từ Tân, ảnh GUI và kịch bản demo từ Đức, sơ đồ tích hợp từ Nguyên theo phân công trên main. Sắp xếp Word và slide theo thứ tự bài toán, dữ liệu, quy trình, ba đặc trưng, kết quả tìm kiếm, trường hợp sai và hạn chế.

## Bài giảng nên đọc trước

- **Bài 8, trang 15, 23 và 44** giải thích cách chuẩn hóa histogram, hạn chế khi bỏ qua vị trí màu và cách tạo LBP từ cửa sổ 3×3. Dùng ví dụ hoán đổi hai nửa ảnh để trình bày hạn chế đó.
- **Bài 9, trang 29–31** trình bày cách chọn frame đại diện cho shot. Nhóm dùng frame gần histogram trung bình cảnh cho chỉ mục. Quy cách 72 chiều, thứ tự bit LBP và pHash theo mục Stage 2 của nhóm.
