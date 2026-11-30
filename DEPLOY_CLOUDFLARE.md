# Hướng dẫn Triển khai (Deploy Guide)
## Kiến trúc Serverless 100% Miễn phí & Bền bỉ

- **Frontend (FE)**: **Cloudflare Pages** (Lưu trữ và phân phối Static HTML/CSS/JS toàn cầu với tốc độ cao)
- **Backend (BE)**: **Cloudflare Workers** (Chạy Serverless Edge API, xử lý tra cứu Jisho, Kanji, dịch nghĩa)
- **Database (DB)**: **Google Cloud Firestore** (NoSQL Database lưu trữ từ vựng, flashcard, hội thoại Kaiwa đồng bộ thời gian thực)

---

## 1. Chuẩn bị Cơ sở dữ liệu Firebase Firestore (DB)

1. Truy cập [Firebase Console](https://console.firebase.google.com/) và đăng nhập tài khoản Google.
2. Bấm **Add project** (Tạo dự án mới), đặt tên ví dụ: `nihongo-vocab`.
3. Trong menu bên trái, chọn **Build** -> **Firestore Database** -> Bấm **Create database**.
4. Chọn vị trí máy chủ (nên chọn `asia-southeast1` hoặc `asia-east1` để gần Việt Nam nhất).
5. Ở bước chọn Security Rules, chọn **Start in test mode** (hoặc cấu hình Rules cho phép đọc ghi):
   ```javascript
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /{document=**} {
         allow read, write: if true;
       }
     }
   }
   ```
6. Vào mục **Project Settings** (biểu tượng bánh răng ⚙️ ở góc trái trên):
   - Sao chép **Project ID** (Ví dụ: `nihongo-vocab-12345`).
   - Sao chép **Web API Key** (nếu có trong phần General).

---

## 2. Triển khai Backend lên Cloudflare Workers (BE)

Mã nguồn Backend Cloudflare Worker đã được tạo sẵn trong thư mục `worker/`.

### Bước 2.1: Cấu hình thông tin Firebase vào Worker
Mở file `worker/wrangler.toml` và cập nhật Project ID của bạn:
```toml
name = "nihongo-worker"
main = "src/index.js"
compatibility_date = "2024-11-01"

[vars]
FIRESTORE_PROJECT_ID = "YOUR_FIREBASE_PROJECT_ID"   # Thay bằng Project ID của bạn
FIREBASE_API_KEY = "YOUR_FIREBASE_WEB_API_KEY"       # Tùy chọn (nếu có)
```

### Bước 2.2: Đăng nhập và Deploy Worker
Mở terminal tại máy tính của bạn và chạy:

```bash
cd worker

# 1. Cài đặt Wrangler CLI (nếu chưa có)
npm install

# 2. Đăng nhập vào Cloudflare (sẽ tự mở trình duyệt để xác thực 1 lần)
npx wrangler login

# 3. Deploy Worker lên Cloudflare Edge toàn cầu
npx wrangler deploy
```

Sau khi deploy thành công, Wrangler sẽ hiển thị URL Worker của bạn, ví dụ:
👉 `https://nihongo-worker.<your-subdomain>.workers.dev`

Kiểm tra nhanh bằng cách mở trình duyệt vào link:
`https://nihongo-worker.<your-subdomain>.workers.dev/api/categories`

---

## 3. Triển khai Frontend lên Cloudflare Pages (FE)

Mã nguồn Frontend đã sẵn sàng trong thư mục `dist/` (hoặc build tự động bằng script `python build_pages.py`).

### Cách A: Deploy qua Wrangler CLI (Nhanh nhất - 1 lệnh)
Từ thư mục gốc dự án:
```bash
# 1. Tạo bản build mới nhất cho dist
python build_pages.py

# 2. Deploy thẳng thư mục dist lên Cloudflare Pages
npx wrangler pages deploy dist --project-name nihongo-notebook
```
Lần đầu chạy, Wrangler sẽ hỏi bạn có muốn tạo project `nihongo-notebook` không, chọn **Yes**.

### Cách B: Kết nối qua GitHub (Tự động cập nhật mỗi khi commit)
1. Đẩy code lên repository GitHub cá nhân của bạn.
2. Đăng nhập [Cloudflare Dashboard](https://dash.cloudflare.com/) -> Vào **Workers & Pages** -> **Create application** -> **Pages** -> **Connect to Git**.
3. Chọn repo GitHub của bạn:
   - **Build command**: `python build_pages.py`
   - **Build output directory**: `dist`
4. Bấm **Save and Deploy**.

---

## 4. Kết nối Frontend (Pages) với Backend (Worker)

Để Frontend trên Cloudflare Pages gọi API vào Worker của bạn:

1. **Cách 1 (Tự động chuyển tiếp qua Cloudflare Routes / Functions)**:
   Nếu Pages và Worker cùng nằm trên một domain, hệ thống tự động nhận `/api/*`.

2. **Cách 2 (Cấu hình qua file cấu hình hoặc biến toàn cục)**:
   Mở file `dist/index.html` (hoặc `templates/index.html`), thêm 1 dòng trước thẻ gọi script `app.js`:
   ```html
   <script>
     window.API_BASE_URL = "https://nihongo-worker.<your-subdomain>.workers.dev";
   </script>
   <script src="/static/js/app.js"></script>
   ```
   Hoặc trên trình duyệt, bạn chỉ cần mở DevTools Console (F12) và gõ:
   ```javascript
   localStorage.setItem('NIHONGO_API_BASE', 'https://nihongo-worker.<your-subdomain>.workers.dev');
   location.reload();
   ```

---

## 5. Lợi ích của Kiến trúc này
- ⚡ **Tốc độ cực nhanh**: Chạy trên hạ tầng Edge của Cloudflare tại hơn 300 thành phố trên thế giới (kể cả Việt Nam).
- 📱 **Sử dụng mọi lúc mọi nơi**: Chạy được trên cả điện thoại (iOS/Android), máy tính bảng và máy tính cá nhân.
- 💰 **100% Miễn phí vĩnh viễn**: Nằm hoàn toàn trong hạn mức Free Tier hào phóng của Cloudflare (100.000 requests/ngày) và Google Cloud Firestore (50.000 reads, 20.000 writes/ngày).
- 🛡️ **Bền bỉ & An toàn**: Không cần duy trì máy chủ hay lo lắng server bị tắt; dữ liệu từ vựng và hội thoại Kaiwa được lưu trữ vĩnh viễn trên đám mây Firestore.
