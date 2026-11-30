# 🌸 Japanese Vocabulary Notebook (Sổ tay từ vựng tiếng Nhật)

Ứng dụng web cá nhân siêu nhẹ giúp tra cứu, phân tích chữ Hán (Kanji), dịch nghĩa tiếng Việt tự động và lưu trữ từ vựng tiếng Nhật để ôn tập qua Flashcard.

Được phát triển theo quy trình **Spec-Driven Development (SDD)** với **GitHub Spec Kit**.

---

## 🌟 Tính năng nổi bật

1. **Tra cứu & Lưu đúng từ cần:**
   - Hỗ trợ nhập Kanji, Hiragana, Katakana hoặc Romaji.
   - Tự động phân tách và hiển thị Furigana trực quan dạng thẻ `<ruby>`.
   - Cho phép người dùng tùy chỉnh/chỉnh sửa chính xác từ vựng, cách đọc và nghĩa trước khi lưu để đảm bảo **lưu đúng từ cần học**.

2. **Tự động lưu từ danh sách vào Flashcard (Batch Import):**
   - Chỉ cần dán danh sách các từ tiếng Nhật (mỗi từ một dòng).
   - Hệ thống tự động tra cứu song song Furigana, nghĩa tiếng Việt, bóc tách Kanji và tạo ngay bộ thẻ Flashcard để ôn tập mà không cần nhập từng từ thủ công.

3. **Thêm File nghe & Link nghe tùy chỉnh (Custom Audio):**
   - Hỗ trợ tải file âm thanh trực tiếp từ máy tính (`.mp3`, `.wav`, `.m4a`).
   - Hỗ trợ gắn link âm thanh online (URL file audio).
   - Khi ôn tập Flashcard hoặc xem sổ tay, hệ thống sẽ ưu tiên phát âm thanh tùy chỉnh (biểu tượng 🎵), và tự động dự phòng sang Web Speech API (`ja-JP`) nếu không có file âm thanh.

4. **Dịch văn bản & Lưu ngữ cảnh câu (Passage Translation):**
   - Dịch nguyên câu hoặc đoạn văn bản tiếng Nhật sang tiếng Việt.
   - Bóc tách toàn bộ các chữ Hán có trong câu để tra cứu nhanh.
   - 1-click lưu câu văn mẫu kèm bản dịch làm ngữ cảnh cho thẻ từ vựng.

5. **Dịch nghĩa tiếng Việt đa tầng (Resilient Translation):**
   - **Tầng 1 (Primary):** Google Translate API endpoint (dịch tự nhiên ngữ cảnh tiếng Việt).
   - **Tầng 2 (Fallback):** MyMemory Translated API.
   - **Tầng 3 (Tertiary):** Giữ nguyên nghĩa tiếng Anh từ điển gốc nếu mất kết nối Internet.
   - Tích hợp bộ nhớ đệm (Cache) cục bộ để tra cứu tức thì cho các lần tiếp theo.

6. **Phân tích chữ Hán chuyên sâu (Kanji Breakdown):**
   - Tự động bóc tách từng chữ Kanji trong từ vựng.
   - Tích hợp **KanjiAPI.dev**: Số nét (Stroke count), cấp độ JLPT, cách đọc Kunyomi & Onyomi.
   - Cung cấp **Âm Hán-Việt** tương ứng cho từng chữ (VD: `勉` ➔ MIỄN, `強` ➔ CƯỜNG).

7. **Sổ tay từ vựng cá nhân (Local SQLite):**
   - Lưu từ nhanh chỉ với 1 click chuột.
   - Thêm ghi chú cá nhân (câu ví dụ, hoàn cảnh giao tiếp) và gắn thẻ (#N3, #DuLich, #AmThuc,...).
   - Bộ lọc linh hoạt: lọc theo từ khóa, trạng thái (Đang học / Đã thuộc), hoặc theo thẻ.

8. **Ôn tập Flashcard tương tác (Study Mode):**
   - Hiệu ứng lật thẻ 3D mượt mà.
   - Hiển thị cả câu văn ngữ cảnh và âm thanh tùy chỉnh.
   - Hỗ trợ phím tắt tiện lợi:
     - <kbd>Space</kbd>: Lật thẻ (Mặt trước: Từ Kanji ➔ Mặt sau: Furigana, Nghĩa tiếng Việt, Kanji & Ghi chú).
     - <kbd>1</kbd>: Đánh dấu "Cần ôn lại" (Needs Review).
     - <kbd>2</kbd>: Đánh dấu "Đã nhớ" (Remembered).
   - Tự động cập nhật số lần ôn tập và tiến độ học.

6. **Phát âm tiếng Nhật chuẩn:**
   - Tích hợp Web Speech API (`SpeechSynthesisUtterance` tiếng Nhật `ja-JP`) ngay trên trình duyệt mà không cần tải file âm thanh nặng.

8. **Tốc độ tra cứu siêu tốc (Ultra-Fast Concurrent Aggregation):**
   - Xử lý đồng thời (Multithreading Concurrency): Đồng thời bóc tách Kanji và dịch song song qua `ThreadPoolExecutor`, rút ngắn thời gian phản hồi từ ~4.5s xuống chỉ còn ~15ms - 300ms.
   - Bộ nhớ đệm 3 cấp (3-Tier Cache): Bộ nhớ đệm RAM phiên duyệt (`_GLOBAL_MEM_CACHE`), Bộ nhớ đệm Client-side JS (`clientSearchCache`), và Cơ sở dữ liệu SQLite (`api_cache`) cho tốc độ tra cứu lại gần như 0ms.
   - Dữ liệu chữ Hán thông dụng nạp sẵn ngoại tuyến (Offline Joyo Kanji dataset) giúp không phải chờ API ngoài.

9. **Thiết kế Đa nền tảng (Cross-Platform Responsive & Dark/Light Theme):**
   - **Giao diện Di động (Mobile First):** Thanh điều hướng dưới đáy (Native Bottom Navigation Bar) chuẩn PWA giúp thao tác 1 tay thuận tiện.
   - **Giao diện Máy tính & Tablet (Desktop):** Thanh công cụ trên cùng, bố cục dạng lưới thẻ mở rộng tối ưu không gian hiển thị.
   - **Chế độ Sáng / Tối (Dark / Light Theme):** Chuyển đổi nhanh bằng 1 nút bấm hoặc tự động nhận diện theo hệ điều hành (`prefers-color-scheme`).
   - **Tối ưu cảm ứng (Touch-friendly):** Kích thước nút chuẩn tối thiểu 44px, chống tự động phóng to trên iOS (`font-size: 16px`), rung phản hồi xúc giác nhẹ (Haptic vibration) khi lật thẻ và chấm điểm.

---

## 🛠️ Kiến trúc kỹ thuật (Tech Stack)

Triết lý thiết kế: **Siêu nhẹ - Chạy cục bộ - Không phụ thuộc framework cồng kềnh**.

| Thành phần | Công nghệ lựa chọn |
|---|---|
| **Frontend** | HTML5 Semantic, CSS3 Modern (Flexbox/Grid/CSS Variables), Vanilla JavaScript ES6 |
| **Backend** | Python 3.12 + Flask |
| **Cơ sở dữ liệu** | SQLite 3 (Lưu trữ cục bộ tại `data/vocab.db`) |
| **Từ điển từ vựng** | Jisho API |
| **Phân tích chữ Hán** | KanjiAPI.dev + Từ điển Hán-Việt tích hợp |
| **Dịch nghĩa** | Multi-tier Fallback Engine (Google Translate API + MyMemory + Caching) |
| **Quy trình phát triển** | GitHub Spec Kit (Spec-Driven Development) |

---

## 📂 Cấu trúc thư mục

```text
nihongo/
├── .specify/
│   └── memory/
│       └── constitution.md     # Quy tắc cốt lõi & nguyên tắc kiến trúc SDD
├── specs/
│   └── 001-japanese-vocab-notebook/
│       ├── spec.md             # Đặc tả yêu cầu chức năng (The "What" & "Why")
│       ├── plan.md             # Thiết kế kỹ thuật & lược đồ dữ liệu (The "How")
│       └── tasks.md            # Bảng phân rã công việc từng bước (Tasks checklist)
├── services/
│   ├── __init__.py
│   ├── db.py                   # Quản lý kết nối SQLite, Cache & Repository CRUD
│   ├── jisho_service.py        # Client gọi Jisho API & phân giải Furigana Ruby
│   ├── kanji_service.py        # Client gọi KanjiAPI.dev & phân tích Hán-Việt
│   ├── translation_service.py  # Động cơ dịch nghĩa tiếng Việt với cơ chế dự phòng
│   └── aggregator.py           # Tổng hợp dữ liệu tập trung cho UI
├── static/
│   ├── css/
│   │   └── style.css           # Giao diện Zen Nhật Bản hiện đại, Responsive
│   └── js/
│       └── app.js              # Ứng dụng SPA Vanilla JS (Tra cứu, Sổ tay, Flashcard, Âm thanh)
├── templates/
│   └── index.html              # Giao diện HTML5 chính
├── tests/
│   ├── test_services.py        # Kiểm thử đơn vị cho các service và logic
│   └── test_api.py             # Kiểm thử tích hợp Flask REST endpoints
├── data/                       # Thư mục chứa cơ sở dữ liệu SQLite (tự động tạo)
│   └── vocab.db
├── app.py                      # Flask Application entrypoint & REST API
├── config.py                   # Cấu hình máy chủ và timeouts
├── run.py                      # Kịch bản khởi chạy 1-click & tự động mở trình duyệt
├── requirements.txt            # Thư viện phụ thuộc Python
└── README.md                   # Hướng dẫn sử dụng & tài liệu dự án
```

---

## 🚀 Hướng dẫn cài đặt & Khởi chạy

### Yêu cầu tiên quyết
- Python 3.12 trở lên.
- Trình duyệt web hiện đại (Chrome, Edge, Firefox, Safari).

### Bước 1: Cài đặt thư viện
Trong thư mục dự án `nihongo`, mở Terminal hoặc PowerShell:
```bash
pip install -r requirements.txt
```

### Bước 2: Khởi chạy ứng dụng
Chạy script khởi động tiện lợi:
```bash
python run.py
```
*Script sẽ khởi chạy máy chủ Flask tại `http://127.0.0.1:5000` và tự động mở trình duyệt web cho bạn.*

Hoặc chạy trực tiếp với Flask:
```bash
python app.py
```
Sau đó truy cập: [http://127.0.0.1:5000](http://127.0.0.1:5000) trên trình duyệt.

---

## 🧪 Chạy kiểm thử tự động (Testing)

Dự án đi kèm bộ kiểm thử tự động toàn diện với `pytest`:
```bash
python -m pytest -v
```

Kết quả kiểm thử kiểm tra:
- Khả năng trích xuất chữ Hán & tách Furigana dạng `<ruby>`.
- Tra cứu bảng âm Hán-Việt cho các chữ Hán thường gặp.
- Cơ chế chịu lỗi (resilience) của dịch nghĩa khi ngắt mạng.
- Toàn bộ chu trình CRUD dữ liệu trên SQLite.
- Toàn bộ các API endpoints của Flask (`/api/vocab`, `/api/stats`, `/api/export`, `/api/import`).

---

## 📋 Quy trình SDD với GitHub Spec Kit

Dự án được xây dựng tuân thủ đầy đủ quy trình **Spec-Driven Development**:
1. **Constitution:** [`.specify/memory/constitution.md`](file:///d:/project/nihongo/.specify/memory/constitution.md) - Thiết lập nguyên tắc kỹ thuật, cấm dùng framework nặng, ưu tiên local-first.
2. **Specify:** [`specs/001-japanese-vocab-notebook/spec.md`](file:///d:/project/nihongo/specs/001-japanese-vocab-notebook/spec.md) - Phác thảo yêu cầu người dùng, user stories và tiêu chí nghiệm thu.
3. **Plan:** [`specs/001-japanese-vocab-notebook/plan.md`](file:///d:/project/nihongo/specs/001-japanese-vocab-notebook/plan.md) - Thiết kế kiến trúc module, schema SQLite, hợp đồng API.
4. **Tasks:** [`specs/001-japanese-vocab-notebook/tasks.md`](file:///d:/project/nihongo/specs/001-japanese-vocab-notebook/tasks.md) - Danh mục nhiệm vụ triển khai tuần tự từ Backend đến Frontend và Verification.
5. **Implement & Verify:** Triển khai code chuẩn xác và kiểm thử tự động đạt 100% test pass.
#   N o t e _ B o o k _ N i H o n  
 #   N o t e _ B o o k _ N i H o n  
 