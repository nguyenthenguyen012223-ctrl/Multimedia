# HƯỚNG DẪN TRIỂN KHAI PROJECT NHÓM (4 THÀNH VIÊN)

**Đề tài:** Xây dựng hệ thống tìm kiếm và định vị đoạn video tương tự dựa trên đặc trưng màu sắc HSV Histogram, đặc trưng kết cấu LBP, mã băm cảm nhận pHash, lập chỉ mục K-Means và thuật toán so khớp chuỗi thời gian Subsequence DTW.

**Project:** VideoRetrieval | **Leader:** Nguyên | **Thành viên:** Tân, Hiếu, Đức | **Mục tiêu:** MVP trong 48 giờ.

> Single Source of Truth: mọi thành viên và công cụ AI phải tuân thủ tài liệu này. Các API và tham số dưới đây là chuẩn đề xuất cần Leader chốt trước khi lập trình; không phải mã nguồn đã được kiểm thử.

## MỤC LỤC

1. [Kiến trúc và quy ước chung](#1-kien-truc)
2. [Cấu trúc thư mục và phân công](#2-cau-truc)
3. [Requirements](#3-requirements)
4. [Triển khai chi tiết từng giai đoạn](#4-trien-khai)
5. [Hướng dẫn chạy, Git, xử lý lỗi và bộ prompt](#5-phoi-hop)

---

<a id="1-kien-truc"></a>
## 1. Kiến trúc và quy ước chung

### 1.1. Luồng dữ liệu End-to-End

```text
Video nguồn + video truy vấn (Tân)
  -> Frame Extraction (2 FPS) -> chuỗi frame đều
  -> Shot Detection -> Keyframe Extraction (nhánh lập chỉ mục)
  -> HSV Histogram + LBP + pHash (Hiếu)
  -> K-Means và lọc ứng viên (Đức)
  -> Hamming (Đức) + Cosine (Nguyên) -> frame_distance và Subsequence DTW (Nguyên)
  -> Top 5 video + điểm + mốc thời gian
  -> Tkinter (Đức) / đánh giá Ground Truth (Tân)
```

**Bắt buộc:** DTW sử dụng chuỗi frame lấy mẫu đều, không chỉ dùng keyframe. Ground Truth chỉ dùng đánh giá, không dùng để tìm kiếm. Lập chỉ mục trên video nguồn, không fit lại bằng video truy vấn.

### 1.2. Danh sách 10 công đoạn

| STT | Công đoạn | Người phụ trách |
|---|---|---|
| 1 | Frame Extraction (OpenCV) | Tân |
| 2 | Shot Boundary Detection | Tân |
| 3 | Keyframe Extraction | Tân |
| 4 | HSV Histogram | Hiếu |
| 5 | LBP | Hiếu |
| 6 | pHash (DCT tự viết) | Hiếu |
| 7 | Hamming Distance | Đức |
| 8 | Cosine Similarity | Nguyên |
| 9 | K-Means | Đức |
| 10 | Subsequence DTW | Nguyên |

### 1.3. Schema và API chuẩn

Tất cả thời gian tính bằng giây, đường dẫn tương đối với thư mục project, pixel BGR số nguyên 0–255. Các hàm nhận list Python, không nhận ndarray làm giao diện chung.

| Hàm | Đầu vào | Đầu ra |
|---|---|---|
| `extract_frames(path, sample_fps=2)` | Đường dẫn video | Iterator dict `frame_index`, `timestamp`, `pixels` |
| `detect_shots(histograms, threshold=0.5)` | Danh sách histogram chuẩn hóa | Danh sách chỉ số bắt đầu cảnh, gồm 0 nếu có frame |
| `select_keyframes(histograms, boundaries)` | Histogram và ranh giới | Danh sách chỉ số frame lấy mẫu |
| `hsv_histogram(pixels)` | BGR | list float 72 chiều (8×3×3) |
| `lbp_histogram(pixels)` | BGR | list float 256 chiều |
| `phash(pixels)` | BGR | Chuỗi 64 ký tự 0/1 |
| `hamming_distance(a,b)` | Hai hash | int 0–64 |
| `cosine_similarity(a,b)` | Hai vector cùng chiều | float, vector 0 trả 0 |
| `kmeans(vectors,k,seed=42,max_iter=30)` | Vector cùng chiều | dict `centroids`, `labels` |
| `frame_distance(a,b)` | Hai dict đặc trưng | float 0–1 |
| `subsequence_dtw(query,source)` | Hai chuỗi đặc trưng | dict `cost`, `start_index`, `end_index` (inclusive) |
| `build_index(video_dir)` | Thư mục nguồn | Tạo cache và index; trả metadata |
| `search(query_path,video_dir,top_k=5,use_index=True)` | Video truy vấn và nguồn | list dict kết quả |

```json
{"video_id":"video_001.mp4","frames":[{"frame_index":0,"timestamp":0.0,"hsv":[],"lbp":[],"phash":""}],"keyframe_indices":[0],"duration":30.0,"schema_version":1}
```

Ví dụ trên chỉ minh họa schema; vector và hash thực phải đủ kích thước. `keyframe_indices` là chỉ số trong chuỗi lấy mẫu, không phải frame_index gốc.

```json
{"video_id":"video_001.mp4","score":0.92,"start_time":5.0,"end_time":10.0,"cost":0.08}
```

Điểm cao hơn tốt hơn, `score=1/(1+cost)`; ví dụ minh họa làm tròn. `end_time` là mốc kết thúc loại trừ, giới hạn bằng duration. Sắp xếp theo cost tăng dần rồi video_id. Không tự đổi schema; Leader duyệt thay đổi.

---

<a id="2-cau-truc"></a>
## 2. Cấu trúc thư mục và phân công

```text
VideoRetrieval/
├── README.md
├── AGENTS.md
├── .gitignore
├── requirements.txt
├── config.py
├── main.py
├── retrieval.py
├── interface.py
├── evaluation.py
├── algorithms/
│   ├── __init__.py
│   ├── frame_extraction.py
│   ├── shot_detection.py
│   ├── keyframe_extraction.py
│   ├── hsv_histogram.py
│   ├── lbp.py
│   ├── phash.py
│   ├── hamming.py
│   ├── cosine.py
│   ├── kmeans.py
│   └── subsequence_dtw.py
├── utils/
│   ├── __init__.py
│   ├── video_utils.py
│   ├── image_utils.py
│   └── storage.py
├── database/
│   ├── videos/          # Drive, không commit
│   ├── features/        # Cache local
│   └── index/           # Cache local
├── data/
│   ├── queries/         # Drive, không commit
│   ├── ground_truth.json
│   └── dataset_manifest.json
├── tests/
├── results/
└── docs/
    ├── TAN_PROGRESS.md / TAN_REPORT.md / TAN_HANDOVER.md
    ├── HIEU_PROGRESS.md / HIEU_REPORT.md / HIEU_HANDOVER.md
    ├── DUC_PROGRESS.md / DUC_REPORT.md / DUC_HANDOVER.md
    └── NGUYEN_PROGRESS.md / NGUYEN_REPORT.md / NGUYEN_HANDOVER.md
```

| Thành viên | Vai trò | File chính | Branch | Giờ dự kiến |
|---|---|---|---|---|
| Tân | Dataset, tiền xử lý, thực nghiệm | frame_extraction, shot_detection, keyframe_extraction, video_utils, evaluation.py, data JSON, results | `feature/video-preprocessing` | 7–10 |
| Hiếu | Đặc trưng, báo cáo, slide | hsv_histogram, lbp, phash, image_utils, báo cáo tổng hợp | `feature/visual-features` | 8–11 |
| Đức | Hamming, index, GUI, demo | hamming, kmeans, storage, interface.py | `feature/indexing-ui` | 8–11 |
| Nguyên | Cosine, khoảng cách frame, DTW, backend, tích hợp, Git | cosine, subsequence_dtw, retrieval.py, main.py, config.py, README, AGENTS, requirements | `feature/retrieval` | 9–12 |

Nhóm chia 10 công đoạn theo tỷ lệ 3–3–2–2. Tân và Hiếu mỗi người phụ trách 3 công đoạn. Đức và Nguyên mỗi người phụ trách 2 công đoạn, đồng thời đảm nhận giao diện và backend tương ứng. Mỗi thành viên tự tạo nhánh khi bắt đầu làm.

Mỗi người sở hữu test và ba file tài liệu cá nhân. Không sửa file người khác khi chưa thống nhất. Thời gian chỉ là ước tính, có thể vượt nếu Python thuần xử lý chậm.

<a id="3-requirements"></a>
## 3. Requirements

- Windows 10/11, Linux hoặc macOS; Python 3.11 đề xuất thống nhất; Git; VS Code và Codex (tùy chọn).
- CPU 4 nhân, RAM 8 GB, ổ trống 5 GB là cấu hình mục tiêu đề xuất; chưa benchmark.
- `requirements.txt` đề xuất: `opencv-python>=4.10,<5`. Leader khóa phiên bản thực tế sau khi kiểm thử trên máy nhóm.
- OpenCV chỉ đọc video, lấy metadata, tách frame. `.tolist()` để chuyển pixel sang list được phép; không import NumPy trực tiếp dù OpenCV phụ thuộc NumPy.
- Cấm dùng NumPy/SciPy/sklearn/Pillow hoặc hàm `cv2.resize`, `cvtColor`, `calcHist`, `dct` để thay thế thuật toán. Dùng math, random, json, pathlib, tkinter, unittest, threading, queue, csv, time.
- Tkinter cần cài theo hệ điều hành nếu thiếu. FFmpeg chỉ dùng chuẩn bị dataset nếu giảng viên cho phép, không là thuật toán chính.

| Tham số config.py | Mặc định đề xuất |
|---|---|
| SAMPLE_FPS | 2 |
| IMAGE_SIZE | 64×64 (resize nearest-neighbor tự viết) |
| PHASH_SIZE | 32×32 |
| SHOT_THRESHOLD | 0.5 |
| K | 8, giới hạn theo số vector |
| SEED | 42 |
| TOP_K | 5 |
| CANDIDATE_LIMIT | 10 video |
| WEIGHTS | HSV 0.4, LBP 0.3, pHash 0.3 |

---

<a id="4-trien-khai"></a>
## 4. Cách viết và triển khai mã nguồn chi tiết từng giai đoạn

### Stage 0 — Dataset (Tân)

- [ ] Thu thập 15–30 video MP4, ưu tiên 30–120 giây, có quyền sử dụng; ghi URL nguồn, giấy phép, thời lượng, tên file vào manifest.
- [ ] Tạo ít nhất 15 truy vấn 5–10 giây, ghi mốc cắt thực tế; ưu tiên nhiều video nguồn khác nhau. Có thể bổ sung truy vấn biến đổi nếu được phép.
- [ ] Đóng gói `dataset.zip` giữ nguyên cây `database/videos/` và `data/queries/`; tải Drive, cấp quyền nhóm, gửi link Nguyên cập nhật README. Commit JSON và manifest, không commit video.
- [ ] Kiểm tra tất cả file trong manifest mở được; đối chiếu ground truth với thời lượng. Nếu chưa có dữ liệu thật, dùng fixture nhỏ ghi rõ synthetic.

```json
[{"query":"query_001.mp4","source":"video_003.mp4","start_time":15.0,"end_time":23.0}]
```

### Stage 1 — Tiền xử lý (Tân)

- Frame Extraction: dùng VideoCapture, kiểm tra FPS, đọc tuần tự, lấy frame gần nhất với các mốc n/sample_fps; không lặp frame nếu FPS nguồn thấp hơn. Timestamp từ frame_index/FPS cho video CFR; ghi hạn chế với VFR. Giải phóng capture trong finally. Không giữ toàn bộ pixel video trong RAM.
- Shot Detection: histogram mức xám 32 bin, mức xám = 0.299R+0.587G+0.114B; chuẩn hóa L1. Khoảng cách = 0.5 × tổng |h1-h2|. Nếu vượt threshold thì bắt đầu cảnh mới. Tính histogram trên ảnh thu nhỏ tự viết hoặc lấy mẫu pixel có quy ước cố định.
- Keyframe: chọn frame có histogram gần histogram trung bình cảnh nhất theo L1; hòa điểm chọn frame sớm nhất. Cảnh một frame chọn chính nó. Giữ timestamp và chỉ số gốc. Độ phức tạp tuyến tính theo số frame với số bin cố định.
- Test: video lỗi, video ngắn, timestamp tăng, histogram giống/khác, cảnh một frame, chuỗi rỗng. Bàn giao ba module và tài liệu API.

### Stage 2 — Đặc trưng (Hiếu)

- `image_utils.py`: resize nearest-neighbor với tọa độ nguồn floor(x*W/w), floor(y*H/h); grayscale tự viết; BGR sang HSV bằng max/min/delta, H trong [0,360), S,V trong [0,1]. Xử lý delta=0 và max=0.
- HSV Histogram: 8 bin H, 3 bin S, 3 bin V; chỉ số (h*3+s)*3+v; clamp bin cuối; chuẩn hóa L1. Tổng bằng 1 với ảnh hợp lệ.
- LBP: duyệt pixel nội vùng, 8 láng giềng theo chiều kim đồng hồ bắt đầu góc trên trái, bit i = 1 nếu láng giềng >= tâm; histogram 256 bin chuẩn hóa L1. Ảnh quá nhỏ báo lỗi rõ.
- pHash: resize 32×32, grayscale, DCT-II 2D tự viết (tách hai chiều hoặc chỉ tính 8×8 hệ số thấp); cache bảng cosine; lấy median của 63 hệ số AC trong khối 8×8, so sánh 64 hệ số với median, quy ước `>` cho bit 1. Không gọi DCT thư viện. Cố định thứ tự row-major.
- Test ảnh đồng màu, ảnh thay đổi nhẹ, ảnh khác nhau, kích thước vector, hash 64 bit, kết quả lặp lại. Bàn giao module, báo cáo công thức, tổng hợp báo cáo và slide sau khi có số liệu Tân.

### Stage 3 — Hamming, K-Means, lưu trữ (Đức) và Cosine, khoảng cách frame (Nguyên)

- Đức viết `hamming_distance` trong `algorithms/hamming.py`, đếm số vị trí bit khác nhau, kiểm tra độ dài và ký tự.
- Nguyên viết `cosine_similarity` trong `algorithms/cosine.py` theo công thức dot/(norm_a*norm_b), vector 0 trả 0; clamp sai số số học.
- Nguyên viết `frame_distance` trong cùng file, gọi Hamming của Đức và kết hợp theo công thức 0.4*(1-cosHSV)+0.3*(1-cosLBP)+0.3*Hamming/64. Với histogram không âm, kết quả thuộc [0,1].
- K-Means Euclidean: vector index = nối HSV và LBP của keyframe; chuẩn hóa L2 từng khối, giữ cùng quy tắc cho query. Khởi tạo tâm từ mẫu bằng random.Random(42); gán tâm gần nhất, cập nhật trung bình, xử lý cụm rỗng bằng chọn lại điểm xa tâm; dừng khi nhãn không đổi hoặc 30 vòng. Không dùng sklearn.
- Index: ánh xạ cluster_id -> tập video_id từ keyframe; query lấy các cụm gần nhất của keyframe và xếp ứng viên theo số lần khớp cụm, tie theo video_id; nếu thiếu ứng viên bổ sung từ toàn bộ nguồn đến giới hạn. Khi tắt index, duyệt toàn bộ video. Ghi nhận khả năng bỏ sót do lọc.
- Cache JSON: schema_version, tham số đặc trưng, dấu vân tay file (size, mtime hoặc hash), centroid, postings. Cache sai phiên bản hoặc nguồn thay đổi phải xây lại. Ghi file tạm rồi replace.
- Nguyên kiểm thử Cosine với vector 0, vector cùng hướng và trực giao, sau đó kiểm tra trọng số của từng đặc trưng.
- Đức kiểm thử Hamming, K không hợp lệ, cụm rỗng, kết quả seed cố định, round-trip JSON và lọc ứng viên.

### Stage 4 — Subsequence DTW và backend (Nguyên)

- Với query dài m và source dài n, D[0][j]=0 cho mọi j; D[i][0]=infinity với i>0. D[i][j]=frame_distance(q[i-1],s[j-1])+min(D[i-1][j-1],D[i-1][j],D[i][j-1]).
- Chọn j kết thúc có D[m][j] nhỏ nhất; truy vết đến hàng 0 để lấy đoạn nguồn inclusive. Tie-break ưu tiên đường chéo rồi dọc rồi ngang; chuẩn hóa cost bằng m cố định. Không giả định cost là xác suất; score=1/(1+cost).
- Đổi chỉ số sang timestamp thực, end_time=min(duration,timestamp[end]+1/sample_fps). Kiểm thử đoạn khớp ở đầu/giữa/cuối, query rỗng, source rỗng, source ngắn, tốc độ khác nhẹ. Cân nhắc giới hạn độ dài đoạn để tránh khớp suy biến; ghi rõ nếu thêm ràng buộc.
- Độ phức tạp O(m*n) thời gian và bộ nhớ khi lưu ma trận truy vết. Chỉ chạy trên ứng viên; benchmark thực tế trước khi tối ưu.
- `retrieval.py`: build_index và search theo API; giữ cache chuỗi frame đều; lọc ứng viên qua Đức; chạy DTW; trả tối đa 5 video khác nhau. Không đọc ground truth. `main.py` cung cấp CLI và mở GUI.
- Review PR, tích hợp, kiểm thử end-to-end, kiểm tra cấm thư viện và chuẩn bị demo.

### Stage 5 — GUI (Đức)

- [ ] Tkinter/ttk: chọn thư mục nguồn, query, nút lập index, tìm kiếm, trạng thái và bảng Top 5 (rank, video, score, start, end).
- [ ] Backend chạy worker thread; queue và root.after cập nhật UI trên main thread; khóa nút khi đang chạy; hiển thị lỗi.
- [ ] Mở video bằng os.startfile trên Windows, subprocess với open/xdg-open trên macOS/Linux; không shell=True. Hiển thị mốc thời gian, không hứa seek tự động nếu trình phát không hỗ trợ.
- [ ] Khi backend chưa có, dùng callback stub ghi rõ chế độ test; không hiển thị kết quả giả như kết quả thật.
- [ ] Test logic bảng và callback; kiểm tra GUI trực quan trên máy có màn hình.

### Stage 6 — Thực nghiệm và báo cáo (Tân + cả nhóm)

Tân viết evaluation.py gọi cùng API search, chạy cùng tập query cho hai chế độ có/không index. Không dùng ground truth để chỉnh kết quả. Ghi thời gian build index riêng, thời gian query bằng perf_counter, cache và cấu hình máy.

- Hit@1, Hit@5 = tỷ lệ query có đúng video nguồn trong top 1/5. Với một video đúng/query, Precision@K = số video đúng trong K / K (ghi rõ quy ước nếu trả ít hơn K).
- Sai số start/end tuyệt đối (giây) chỉ trên query tìm đúng nguồn; báo số mẫu và tỷ lệ không tìm được. Temporal IoU = độ dài giao / độ dài hợp hai đoạn.
- Xuất `results/per_query.csv`, `results/metrics_summary.json`, bảng so sánh runtime và hit rate; không điền số liệu giả. Ghi số query lỗi và lý do.
- Hiếu tổng hợp Word/slide từ báo cáo của từng người, Tân cung cấp bảng thực nghiệm, Đức chuẩn bị ảnh GUI và kịch bản demo, Nguyên cung cấp sơ đồ tích hợp.

---

<a id="5-phoi-hop"></a>
## 5. Hướng dẫn chạy trên máy cá nhân, Git, xử lý lỗi và bộ prompt

### 5.1. Thiết lập môi trường

```bash
git clone <repo-url> VideoRetrieval
cd VideoRetrieval
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p "test_*.py" -v
```

Tải dataset từ link Drive thực do Tân cung cấp, giải nén vào root project. Các lệnh CLI sau là hợp đồng cần Nguyên triển khai, chưa phải lệnh đã chạy thành công:

```bash
python main.py --build-index --video-dir database/videos
python main.py --query data/queries/query_001.mp4 --video-dir database/videos --top-k 5
python main.py --gui
python evaluation.py --video-dir database/videos --ground-truth data/ground_truth.json
```

### 5.2. Quy trình Git và phối hợp

Leader tạo repo, mời thành viên, chốt API/config, tạo skeleton và AGENTS.md. Mỗi người clone, tạo branch từ main mới nhất hoặc checkout branch đã có. Không commit trực tiếp main.

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c feature/video-preprocessing
# Nếu branch đã có: git switch feature/video-preprocessing
# Sau khi viết code và test:
git diff
git add <cac-file-thuoc-pham-vi>
git commit -m "Implement video preprocessing"
git push -u origin feature/video-preprocessing
```

Tạo PR ghi file, API, test thực tế, blocker. Nguyên review rồi merge. Khi cập nhật branch cá nhân, commit hoặc stash thay đổi trước, pull main rồi `git merge main` trên branch cá nhân. Không force push. Không chờ dataset mới code: Hiếu dùng ma trận ảnh, Đức dùng vector, Nguyên dùng chuỗi đặc trưng mẫu.

`.gitignore` đề xuất:

```gitignore
.venv/
__pycache__/
*.pyc
*.mp4
*.avi
*.mov
*.mkv
*.zip
database/features/*
database/index/*
.env
```

Không commit token, video lớn hoặc cache. Commit manifest, ground truth, code, test, báo cáo và kết quả nhẹ. Drive chưa có link thì ghi PENDING, không bịa link.

### 5.3. Xử lý lỗi thường gặp

| Lỗi | Cách xử lý |
|---|---|
| No module named cv2 | Kiểm tra interpreter venv và pip install requirements |
| VideoCapture không mở | Kiểm tra đường dẫn, codec, file hỏng |
| Timestamp sai | Kiểm tra FPS và CFR/VFR; không giả định mọi video 30 FPS |
| HSV/LBP sai chiều | Kiểm tra schema và BGR, bin, chuẩn hóa |
| DTW sai đoạn | Kiểm tra hàng 0, truy vết, inclusive index và timestamp |
| K-Means cụm rỗng | Khởi tạo lại tâm theo quy tắc cố định |
| Chạy quá chậm | Giảm kích thước ảnh, cache cosine, giảm dataset demo; ghi cấu hình |
| GUI treo | Worker thread + queue; không cập nhật Tk từ worker |
| Cache cũ | Xây lại khi schema/config/video đổi |
| Merge conflict | Dừng, trao đổi chủ file, không ghi đè code người khác |

### 5.4. Bộ prompt chuẩn cho 4 thành viên

Dán Prompt 0 trước, rồi prompt riêng vào Codex trong workspace đã clone. Yêu cầu AI đọc tài liệu này trực tiếp. Prompt không bảo đảm tích hợp tự động; API và test mới là tiêu chí xác nhận.

#### Prompt 0 — Master Context Prompt

```text
Chúng tôi làm project VideoRetrieval gồm Nguyên (Leader), Tân, Hiếu, Đức.
Đọc HUONG_DAN_TRIEN_KHAI_PROJECT_VIDEORETRIEVAL.md, README.md, AGENTS.md, config.py và git status trước khi sửa code. Tài liệu là chuẩn chung về API, schema, đường dẫn và phạm vi sở hữu.
Chỉ OpenCV để đọc video/metadata/tách frame. Tự viết 9 thuật toán bằng Python thuần, không import NumPy/SciPy/sklearn/Pillow, không gọi hàm xử lý ảnh có sẵn. Dùng thư viện chuẩn Python. BGR, timestamp giây, sample 2 FPS; giữ chuỗi đều cho DTW và keyframe cho index.
Làm trực tiếp trong workspace, không chỉ trả code mẫu. Kiểm tra branch, không sửa file người khác, không đổi API khi chưa có Leader duyệt. Nếu thiếu module phụ thuộc, dùng fixture/mock rõ ràng để test độc lập. Không bịa dataset, link, test hay số liệu.
Viết docstring tiếng Việt, test unittest, cập nhật PROGRESS/REPORT/HANDOVER của mình. Chỉ đánh dấu hoàn thành khi có bằng chứng. Kiểm tra diff, chuẩn bị commit/PR, hỏi trước khi push; không merge main hoặc force push. Báo blocker và việc cần người dùng thao tác.
```

#### Prompt 1 — Tân

```text
[Dán Prompt 0 trước]
Tôi là Tân, phụ trách Stage 0, 1, 6. Branch: feature/video-preprocessing.
1. Chuẩn bị 15–30 video, manifest, query 5–10 giây, ground truth thực. Hướng dẫn tải Drive và chia sẻ; không commit video.
2. Viết algorithms/frame_extraction.py, shot_detection.py, keyframe_extraction.py, utils/video_utils.py đúng API và công thức Stage 1. Giữ chuỗi đều và keyframe.
3. Viết evaluation.py theo Stage 6; test bằng callback giả lập trước khi backend có. Khi Nguyên bàn giao, chạy thực nghiệm có/không index, xuất CSV/JSON thật.
4. Viết test tiền xử lý và evaluation; báo cáo dataset, công thức, kết quả và hạn chế. Không làm GUI (Đức phụ trách).
5. Tạo docs/TAN_PROGRESS.md, docs/TAN_REPORT.md, docs/TAN_HANDOVER.md. Handover ghi API, ví dụ gọi, file, phụ thuộc, lệnh test, kết quả thật, hạn chế và việc chưa xong.
6. Chạy unittest thuộc phạm vi, kiểm tra git diff, chuẩn bị PR cho Leader.
Bắt đầu kiểm tra workspace, lập checklist, sau đó triển khai các việc độc lập ngay; chỉ hỏi khi gặp blocker hoặc thay đổi hợp đồng chung.
```

#### Prompt 2 — Hiếu

```text
[Dán Prompt 0 trước]
Tôi là Hiếu, phụ trách Stage 2. Branch: feature/visual-features.
1. Viết utils/image_utils.py: resize, grayscale, HSV tự viết.
2. Viết algorithms/hsv_histogram.py (72 chiều), lbp.py (256 chiều), phash.py (64 bit, DCT tự viết) đúng Stage 2.
3. Test ma trận ảnh nhỏ, ảnh đồng màu, biến đổi nhẹ, kích thước và tính ổn định. Đo thời gian thật, tối ưu bảng cosine.
4. Viết báo cáo đặc trưng, tổng hợp báo cáo Word và slide từ phần của cả nhóm; không tự tạo số liệu thực nghiệm.
5. Tạo docs/HIEU_PROGRESS.md, docs/HIEU_REPORT.md, docs/HIEU_HANDOVER.md. Handover ghi API, ví dụ gọi, file, phụ thuộc, lệnh test, kết quả thật, hạn chế và việc chưa xong.
6. Chạy unittest thuộc phạm vi, kiểm tra git diff, chuẩn bị PR cho Leader.
Bắt đầu kiểm tra workspace, lập checklist, sau đó triển khai các việc độc lập ngay; chỉ hỏi khi gặp blocker hoặc thay đổi hợp đồng chung.
```

#### Prompt 3 — Đức

```text
[Dán Prompt 0 trước]
Tôi là Đức, phụ trách Stage 3, 5. Branch: feature/indexing-ui.
1. Viết algorithms/hamming.py, algorithms/kmeans.py và utils/storage.py theo Stage 3. Bàn giao hamming_distance cho Nguyên để tích hợp vào frame_distance.
2. Tự viết K-Means, xử lý cụm rỗng, seed, cache JSON và lọc ứng viên. Test vector và dữ liệu giả lập độc lập.
3. Viết interface.py bằng Tkinter/ttk: chọn video/thư mục, build index, tìm kiếm, Top 5, mở video, worker thread + queue. Dùng callback test nếu backend chưa có.
4. Kiểm thử GUI trên máy có màn hình, bàn giao ảnh giao diện, kịch bản demo và báo cáo. Không phụ trách chạy thực nghiệm toàn hệ thống (Tân phụ trách).
5. Tạo docs/DUC_PROGRESS.md, docs/DUC_REPORT.md, docs/DUC_HANDOVER.md. Handover ghi API, ví dụ gọi, file, phụ thuộc, lệnh test, kết quả thật, hạn chế và việc chưa xong.
6. Chạy unittest thuộc phạm vi, kiểm tra git diff, chuẩn bị PR cho Leader.
Bắt đầu kiểm tra workspace, lập checklist, sau đó triển khai các việc độc lập ngay; chỉ hỏi khi gặp blocker hoặc thay đổi hợp đồng chung.
```

#### Prompt 4 — Nguyên (Leader)

```text
[Dán Prompt 0 trước]
Tôi là Nguyên (Leader), phụ trách Cosine và frame_distance ở Stage 3, Stage 4 và tích hợp. Branch: feature/retrieval.
1. Tạo skeleton, config.py, AGENTS.md, README.md, requirements.txt, .gitignore; chốt API, phân quyền repo và branch.
2. Viết và kiểm thử cosine_similarity và frame_distance trong algorithms/cosine.py theo Stage 3. Viết algorithms/subsequence_dtw.py đúng Stage 4, test truy vết và timestamp.
3. Viết retrieval.py, main.py, tích hợp đặc trưng, index, DTW và GUI; cung cấp build_index/search đúng schema, CLI theo mục 5.1.
4. Review PR, kiểm tra quy định thư viện, chạy end-to-end, hỗ trợ Tân thực nghiệm, phối hợp với Đức chạy demo, nghiệm thu. Không ghi đè phần thành viên khác.
5. Tạo docs/NGUYEN_PROGRESS.md, docs/NGUYEN_REPORT.md, docs/NGUYEN_HANDOVER.md. Handover ghi API, ví dụ gọi, file, phụ thuộc, lệnh test, kết quả thật, hạn chế và việc chưa xong.
6. Chạy unittest thuộc phạm vi, kiểm tra git diff, chuẩn bị PR cho Leader.
Bắt đầu kiểm tra workspace, lập checklist, sau đó triển khai các việc độc lập ngay; chỉ hỏi khi gặp blocker hoặc thay đổi hợp đồng chung.
```

### 5.5. Lịch triển khai 48 giờ

| Mốc | Tân | Hiếu | Đức | Nguyên |
|---|---|---|---|---|
| Sáng ngày 1 | Dataset mẫu, frame | Image utils | Hamming, kiểm thử hash | Skeleton, API, Cosine |
| Chiều ngày 1 | Shot, keyframe, Drive | HSV, LBP, pHash | K-Means, storage | frame_distance, DTW |
| Tối ngày 1 | Test, bàn giao dataset | Test, PR | Index, PR | Tích hợp lần 1 |
| Sáng ngày 2 | Evaluation | Báo cáo cá nhân | GUI | Backend, CLI |
| Chiều ngày 2 | Thực nghiệm | Tổng hợp Word | GUI test | End-to-end |
| Tối ngày 2 | Bảng số liệu | Slide | Ảnh GUI, kịch bản demo | Tích hợp demo, nghiệm thu |

### 5.6. Checklist nghiệm thu chung

- [ ] API/config đã được cả nhóm xác nhận.
- [ ] Dataset thật, manifest, ground truth và link Drive truy cập được.
- [ ] 10 công đoạn chạy được, 9 thuật toán tự viết.
- [ ] Test từng module và end-to-end có log thật.
- [ ] Top 5, điểm, timestamp và GUI hoạt động.
- [ ] So sánh có/không index, báo cáo lỗi và sai số.
- [ ] Bốn bộ tài liệu bàn giao, Word, slide, demo.
- [ ] PR được review, main chạy được trên máy Leader.

**Lưu ý:** 48 giờ là mục tiêu MVP, không phải cam kết. Nếu thiếu thời gian, ưu tiên pipeline chạy đúng, dataset nhỏ hợp lệ, GUI cơ bản và thực nghiệm trung thực; không bỏ thuật toán bắt buộc hoặc tự ý nới quy định thư viện.
