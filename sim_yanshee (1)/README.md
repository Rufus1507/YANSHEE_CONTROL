# 🤖 Trình mô phỏng Robot YanShee (YanShee Robot Web Simulator v4.0)

Trình mô phỏng (Simulator) không cần phần cứng cho robot YanShee, tái tạo chính xác các API REST/WebSocket của robot thật. Cho phép bất kỳ mã điều khiển client nào (sử dụng SDK `openadk` hoặc wrapper `YanAPI.py`) gửi lệnh trực tiếp và quan sát robot phản hồi trực quan trên giao diện Dashboard thời gian thực (góc xoay servo, hoạt ảnh chuyển động, đèn LED, giọng nói TTS, v.v.).

---

## 📂 Cấu trúc thư mục dự án

```text
sim_yanshee/
│
├── backend/                    # Mã nguồn máy chủ Python (Flask + Flask-SocketIO)
│   ├── config.py               # Cấu hình biến môi trường (Cổng, số session tối đa...)
│   ├── main.py                 # Khởi tạo ứng dụng & cấu hình WebSocket
│   ├── action_registry.py      # Đăng ký & quản lý danh sách hành động/động tác
│   ├── actions.json            # Cơ sở dữ liệu động tác và góc quay servo mặc định
│   └── routes/                 # Xử lý các endpoint REST API (motions, led, tts, devices...)
│
├── frontend/                   # Giao diện Dashboard (HTML/CSS/JS thuần, không cần build)
│   ├── index.html              # Trang giao diện chính (Single Page Application)
│   └── static/                 # Tài nguyên tĩnh (các thư viện CSS/JS nội bộ nếu có)
│
├── requirements.txt            # Danh sách các thư viện Python cần cài đặt
├── run.py                      # File chạy simulator: python run.py [port]
├── start.bat                   # File khởi động nhanh trên Windows (click đúp để chạy)
└── README.md                   # Tài liệu hướng dẫn sử dụng (bản dịch Tiếng Việt)
```

---

## 🛠 Yêu cầu chuẩn bị

| Yêu cầu | Phiên bản khuyến nghị | Ghi chú |
|---|---|---|
| **Python** | ≥ 3.10 | Đảm bảo tích chọn "Add Python to PATH" khi cài đặt |
| **pip** | Phiên bản mới nhất | Trình quản lý thư viện Python |
| **Trình duyệt** | Chrome, Edge, Firefox | Dùng để mở giao diện Dashboard |
| **Kết nối mạng** | Cần khi tải thư viện | Các file thư viện JS (Socket.IO, Three.js) được nhúng qua CDN |

---

## 🚀 Hướng dẫn Cài đặt & Khởi chạy (Từng bước)

### Bước 1: Mở Terminal tại thư mục dự án
Mở ứng dụng Command Prompt (cmd) hoặc PowerShell trên máy tính của bạn và di chuyển vào thư mục dự án(bỏ thư mục code ở đâu thì sửa lại cho đúng):
```powershell
cd "c:\Users\Admin\Desktop\CODE\dự án lab\voice_cam_control_yanshee"
```

### Bước 2: Thiết lập cấu hình `.env` (Tùy chọn)
Trong thư mục `sim_yanshee/`, tạo file `.env` bằng cách sao chép từ `.env.example`:
```powershell
copy sim_yanshee\.env.example sim_yanshee\.env
```
*(Bạn có thể mở file `.env` này lên để tùy chỉnh cổng PORT, dung lượng pin mặc định, hoặc thời gian tự động ngắt kết nối session).*

### Bước 3: Cài đặt các thư viện phụ thuộc
Chạy lệnh sau để tự động tải và cài đặt tất cả thư viện cần thiết:
```powershell
pip install -r requirements.txt
```

### Bước 4: Khởi chạy Simulator Server
Chạy máy chủ Simulator bằng lệnh Python kèm cờ `-X utf8` (để tránh lỗi hiển thị ký tự tiếng Việt trên Windows):
```powershell
python -X utf8 sim_yanshee/run.py
```
Khi màn hình hiển thị bảng thông tin dạng hộp sau, server đã sẵn sàng hoạt động:
```text
╔══════════════════════════════════════════════════════════╗
║         YanShee Simulator Server  v4.0                   ║
╠══════════════════════════════════════════════════════════╣
║  REST API  : http://localhost:9090                       ║
║  Dashboard : http://localhost:9090/                      ║
╚══════════════════════════════════════════════════════════╝
```

---

## 🖥 Hướng dẫn kết nối giữa Code Test và Dashboard

Khi bạn chạy các đoạn mã điều khiển thử nghiệm (như `test_1_2.py` hoặc `test_yanshee.py`), mã test sẽ tự động tạo một phiên kết nối (Session) riêng biệt được gán với IP client để đảm bảo tính cô lập (nhiều client có thể mô phỏng song song độc lập). 

Để xem được chuyển động trực quan của code test trên Dashboard:

1. **Mở giao diện Web Dashboard:**
   Truy cập đường dẫn [http://localhost:9090](http://localhost:9090) trên trình duyệt.

2. **Chạy file test điều khiển:**
   Mở một Terminal mới và khởi chạy code test của bạn:
   ```powershell
   python -X utf8 test_1_2.py
   ```

3. **Chọn Session trên Dashboard:**
   * Nhìn lên góc trên bên phải của giao diện Dashboard, tìm mục **Active Session**.
   * Nhấp vào ô chọn (dropdown) và chọn tên session tương ứng với code test của bạn (dạng: `Client [xxxxxxxx] (127.0.0.1)`).
   * **Kết quả:** Kể từ lúc này, mọi động tác bạn nhấn trên bảng điều khiển Terminal (như giơ tay phải, đấm, reset) sẽ được **hoạt họa trực quan** trên robot SVG trên trang Dashboard theo thời gian thực!

---

## ⚙️ Các tham số cấu hình chính (`.env`)

Bạn có thể chỉnh sửa các tham số này trong file `.env`:

| Biến môi trường | Mặc định | Ý nghĩa |
|---|---|---|
| `HOST` | `0.0.0.0` | IP bind server (để `0.0.0.0` nếu muốn truy cập từ máy khác trong mạng LAN) |
| `PORT` | `9090` | Cổng dịch vụ (Trùng khớp với cấu hình port của client kết nối) |
| `MAX_SESSIONS` | `20` | Số lượng robot ảo tối đa được tạo đồng thời |
| `SESSION_TIMEOUT_SECONDS` | `120` | Thời gian tự hủy phiên khi client không gửi dữ liệu (giây) |
| `BATTERY_INITIAL` | `100` | Dung lượng pin xuất phát của robot ảo (%) |
| `BATTERY_ACTION_DRAIN_SECS` | `6` | Tốc độ tiêu hao pin khi robot đang chuyển động (giảm 1% sau mỗi X giây) |
| `BATTERY_IDLE_DRAIN_SECS` | `30` | Tốc độ tiêu hao pin khi robot đứng yên (giảm 1% sau mỗi X giây) |

---

## 🦾 Hoạt ảnh được hỗ trợ hiển thị (Animations)
Khi code test gửi lệnh, robot mô phỏng trên Dashboard hỗ trợ biểu diễn các chuyển động thực tế sau:
* **`RaiseRightHand`**: Robot giơ tay phải lên.
* **`Fight_RSideHi` / `Fight_LSideHi`**: Robot thực hiện chuỗi hoạt ảnh đấm liên tục.
* **`Reset`**: Đưa toàn bộ 17 khớp servo về trạng thái cân bằng đứng thẳng (`stand`).
* **Các động tác mặc định**: `wave`, `dance`, `bow`, `walk_forward`, `sit_down`, `stand_up`, `greet`, `clap`, `hug`, `push_up`.

---

## 📡 API Endpoint tương thích (YanShee ADK)

Tất cả các API được thiết kế để khớp chính xác với phản hồi của firmware chuẩn chạy trên robot thật:

* **Chạy/Dừng chuyển động**: `PUT /v1/motions` (Nhận tham số `"operation": "start"` hoặc `"stop"`).
* **Lấy danh sách động tác**: `GET /v1/motions/list`
* **Lấy trạng thái chuyển động**: `GET /v1/motions` hoặc `GET /v1/motions/status`
* **Lấy mức pin**: `GET /v1/devices/battery`
* **Lấy/Đặt âm lượng**: `GET /v1/devices/volume` & `PUT /v1/devices/volume`
* **Phiên bản thiết bị**: `GET /v1/devices/versions`
* **Mắt đèn LED**: `POST/PUT /v1/robots/led`
* **Phát giọng nói**: `POST/GET/DELETE /v1/robots/tts/play`
* **Phát nhạc**: `PUT /v1/media/music`
