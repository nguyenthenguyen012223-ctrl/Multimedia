# Multimedia – Việc cần hoàn tất trước khi demo


## Tân · Xác nhận thông tin nguồn

Nguyên đã tạo 20 clip thử từ mốc cắt trong ground truth và triển khai evaluation.py. Không cần cắt lại video để chạy thử. Nếu đã có bộ truy vấn gốc, gửi link để đối chiếu riêng.

- [ ] Bổ sung `source_url` và `license` cho 20 bản ghi trong `data/dataset_manifest.json`. Nếu chưa rõ quyền sử dụng, ghi tình trạng và báo nhóm trước khi đưa vào demo. Cập nhật checklist đầu `docs/TAN_PROGRESS.md` và tài liệu bàn giao.
## Hiếu · Đồng bộ cách xử lý ảnh trước khi tạo cache

- [ ] Sửa ví dụ `describe()` trong `docs/HIEU_HANDOVER.md`. Dùng `small = resize(pixels, 64, 64)` cho HSV và LBP. Gọi `phash(pixels)` trên ảnh gốc để hàm tự resize xuống 32×32. Áp dụng giống nhau cho nguồn và truy vấn.
- [ ] Thêm test theo ví dụ trên với ảnh lớn hơn 64×64. Kiểm tra HSV 72 chiều, LBP 256 chiều, tổng mỗi histogram xấp xỉ 1 và pHash đủ 64 bit. Trên frame đầu của video_010, Cosine giữa LBP ảnh gốc và ảnh thu nhỏ chỉ khoảng 0,49 nên cần thống nhất đầu vào.
- [ ] Đo thời gian trên một frame Full HD và một frame 4K. Xem xét giảm số lần duyệt toàn ảnh khi resize, giữ nguyên kiểm tra đầu vào và kết quả đặc trưng.

## Đức · Kiểm tra thao tác mở video và kết quả cũ

- [x] Trong `interface.py`, lưu thư mục nguồn đã dùng cho mỗi lượt tìm kiếm hoặc xóa bảng khi đổi thư mục. Hiện dòng 489 lấy thư mục đang hiển thị nên có thể mở nhầm file cùng tên ở kho khác. Thử tìm ở kho A, chuyển sang B rồi bấm mở kết quả cũ.
- [x] Giới hạn thao tác mở vào file video có phần mở rộng được hỗ trợ. Với kết quả tìm kiếm, kiểm tra đường dẫn sau khi resolve vẫn thuộc kho đã tìm. Thêm test từ chối file ngoài kho và file không phải video trước khi gọi trình mở mặc định.
- [x] Trên bản tích hợp, thử chọn kho, lập chỉ mục, tìm kiếm, mở kết quả và xử lý video lỗi. Gửi ảnh giao diện với dữ liệu thật và kịch bản demo. Ghi rõ nếu còn dùng chế độ TEST STUB.

## Nguyên · Tích hợp và nghiệm thu

Đã tích hợp backend và GUI. Xem [kết quả 93 test và thực nghiệm](KET_QUA_CHAY_THU.md). Cần đối chiếu lại vị trí đoạn khớp của query_003.mp4 và chạy thử trên máy trình bày.
