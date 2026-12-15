# Quy ước phát triển

- Đọc HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md, README.md và config.py. Kiểm tra git status và nhánh trước khi sửa.
- Làm đúng phạm vi mục 2 trên nhánh cá nhân. Tạo PR để Nguyên duyệt. Không commit trực tiếp lên main hoặc force push.
- Giữ API và schema mục 1.3. Trao đổi với Nguyên trước khi thay đổi.
- Chỉ dùng OpenCV để đọc video, metadata và tách frame. Tự viết thuật toán bằng Python thuần theo mục 3 và 4. Không import NumPy, SciPy, sklearn hay Pillow.
- Dùng BGR và thời gian tính bằng giây. Giữ chuỗi lấy mẫu đều 2 FPS cho DTW và keyframe cho chỉ mục.
- Viết unittest trong tests/, ghi kết quả thực tế và phần còn thiếu vào docs/. Không đưa video, cache hoặc dữ liệu giả làm kết quả thực nghiệm vào Git.
