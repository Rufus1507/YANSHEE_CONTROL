# 🤖 TÀI LIỆU VẬN HÀNH HỆ THỐNG YANSHEE AI (INTEGRATED SYSTEM)

Hệ thống biến Robot Yanshee thành **Trợ lý Robot Thông minh**, tích hợp **12 tính năng nâng cao** chạy đồng bộ trên kiến trúc bất đồng bộ (`asyncio` + `EventBus` + đa luồng `threading`). Hệ thống có thể hoạt động độc lập trên máy tính (sử dụng Webcam máy tính và loa PC) hoặc kết nối trực tiếp điều khiển Robot Yanshee qua mạng không dây.

---

## 🌟 PHẦN 1: 12 TÍNH NĂNG VẬN HÀNH TRONG HỆ THỐNG

1. **Nhận diện Khuôn mặt Sinh trắc học (Face Recognition)**:
   - Thuật toán trích xuất đặc trưng `Enhanced (Pixel + HOG + LBP) v2` đạt vector 512 chiều.
   - So khớp Cosine Similarity kết hợp Zero-Centering và biên an toàn (`FACE_SIMILARITY_MARGIN = 0.020`, `FACE_SIMILARITY_THRESHOLD = 0.88`).
   - Kháng khoảng cách (Scale-Invariant), chống nhận nhầm người lạ (`Khách Lạ`).
2. **Chống Giả mạo (Liveness Detection)**:
   - Thử thách ngẫu nhiên cử động (chớp mắt, quay đầu trái/phải, ngửa/cúi mặt, mở miệng, cười) trước khi xác thực.
3. **Quản lý Nguồn Camera Đa năng (Camera Manager)**:
   - Hỗ trợ cả **Webcam máy tính** (OpenCV) và **Camera MJPEG từ đầu Robot Yanshee** (HTTP Stream).
   - Cơ chế hàng đợi kích thước tối đa 2 frame (`MAX_FRAME_QUEUE = 2`) để triệt tiêu độ trễ hình ảnh.
4. **Hàng đợi Hành động Robot Có Ưu tiên (ActionQueue & Greeting)**:
   - Quản lý các lệnh gửi tới robot theo hàng đợi ưu tiên: `VOICE > GESTURE > GREETING > IDLE`.
   - Tự động chào hỏi và thực hiện cử chỉ theo vai trò người dùng (`Admin`, `Teacher`, `Student`, `Guest`, `Stranger`).
5. **Nhận diện Giọng nói Tiếng Việt Tối Ưu (Voice Control)**:
   - Lắng nghe liên tục trên luồng riêng (`threading.Thread`), tự động hiệu chỉnh độ nhạy micro (`energy_threshold`), giảm độ trễ ngắt câu (`pause_threshold = 0.6s`) qua Google Speech Recognition.
   - Hoàn toàn không gây đơ/lag khung hình camera.
6. **Bộ nhớ Thông minh (Smart Memory - `RobotMemory`)**:
   - Quản lý từ khóa lệnh tiếng Việt và ánh xạ tới 39+ động tác cử chỉ thực tế của robot qua file [`data/robot_memory.json`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/data/robot_memory.json).
   - Tự động chuẩn hóa văn bản, làm sạch dấu câu và học từ khóa mới trực tiếp từ Web Dashboard.
7. **Phát âm Tiếng Việt Song Song (Vietnamese TTS & Audio Routing)**:
   - Tạo âm thanh tiếng Việt mượt mà bằng `gTTS`.
   - Hỗ trợ 3 chế độ phát loa qua cấu hình `AUDIO_OUTPUT_MODE`: `"BOTH"` (phát song song cả loa PC và loa robot), `"PC"` (loa máy tính), hoặc `"ROBOT"` (loa robot qua SSH + `mpg123`).
   - Tự động phát qua loa máy tính (`pygame.mixer` / `pyttsx3`) khi robot offline.
8. **Web Dashboard Giám sát Realtime**:
   - Máy chủ FastAPI (`http://127.0.0.1:8000`) cung cấp luồng video trực tiếp, bảng điều khiển chuyển chế độ on-the-fly và WebSocket đẩy sự kiện thời gian thực.
9. **Giám sát Tài nguyên Hệ thống (System Monitor)**:
   - Thu thập thông số CPU, RAM, ổ đĩa, lưu lượng mạng và phát sự kiện `SYSTEM_METRICS` định kỳ 3 giây/lần.
10. **Hạ tầng Cốt lõi (Core Infrastructure)**:
    - Quản lý thông điệp tập trung qua `EventBus`, cơ sở dữ liệu SQLite [`data/yanshee_faceid.db`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/data/yanshee_faceid.db), tự động làm mới bộ nhớ khi có người đăng ký mới (Auto-Reload DB Watchdog), ghi log với `loguru`.
11. **Nhận diện Cử chỉ Tay (Gesture Control)**:
    - Sử dụng MediaPipe Hands để nhận diện các cử chỉ (Xòe tay, Nắm tay, Like, Dislike, Vẫy tay...).
    - Chuyển đổi qua lại mượt mà với chế độ Nhận diện khuôn mặt và Gemini AI.
12. **Bộ não Trí tuệ Nhân tạo Gemini AI (Natural Intent & Speech-to-Speech)**:
    - Trò chuyện tự nhiên, giải đáp câu hỏi và tự động nhận diện ý định hành động tiếng Việt để điều khiển robot.
    - Hỗ trợ **9Router Gateway** (`http://127.0.0.1:20128/v1`) tối ưu token và tự động **Fallback sang Google Gemini API (gemini-3.5-flash-lite)** khi 9Router ngoại tuyến.

---

## 📂 PHẦN 2: CẤU TRÚC THƯ MỤC DỰ ÁN

```text
YANSHEE_CONTROL-main/
├── main.py                  # Entry point chính chạy toàn bộ hệ thống
├── config.py                # File cấu hình duy nhất của toàn bộ hệ thống
├── mode_coordinator.py      # Bộ điều phối trung tâm chuyển đổi 3 chế độ (Face / Gesture / AI)
├── run_ai.py                # Chương trình chạy riêng chế độ Gemini AI (Mic hoặc Phím)
├── requirements.txt         # Danh sách thư viện Python phụ thuộc
├── YanAPI.py                # SDK giao tiếp phần cứng Robot Yanshee
├── activate_env.ps1         # Script kích hoạt nhanh môi trường ảo
├── README.md                # Tài liệu vận hành chính của dự án
├── README_GEMINI_AI.md       # Hướng dẫn chi tiết vận hành bộ não Gemini AI & 9Router
├── camera/                  # Quản lý nguồn camera
│   ├── camera_manager.py       # Bộ điều phối và chuyển nguồn camera
│   ├── camera_source.py        # Interface trừu tượng nguồn camera
│   ├── frame_utils.py          # Tiện ích tiền xử lý frame hình ảnh
│   ├── webcam_camera_source.py # Thu hình từ Webcam laptop/PC
│   └── yanshee_camera_source.py# Thu luồng MJPEG từ đầu Robot Yanshee
├── events/                  # Hệ thống thông điệp tập trung (Event-Driven)
│   ├── event_bus.py            # EventBus bất đồng bộ điều phối toàn hệ thống
│   └── event_types.py          # Định nghĩa danh mục sự kiện chuẩn
├── recognition/             # Nhận diện khuôn mặt & Liveness
│   ├── pipeline.py             # Luồng xử lý pipeline nhận diện
│   ├── face_matcher.py         # So khớp vector khuôn mặt (Cosine + Centroid)
│   ├── embedding_extractor.py  # Trích xuất đặc trưng 512 chiều (Pixel+HOG+LBP)
│   ├── canonical_normalizer.py # Chuẩn hóa khuôn mặt (căn chỉnh kích thước, góc)
│   ├── face_database.py        # Thao tác đọc/ghi vector vào Database
│   └── register_user.py        # Script đăng ký khuôn mặt người dùng mới
├── vision/                  # Thị giác máy tính cơ bản
│   ├── face_detector.py        # Bắt vị trí khuôn mặt bằng MediaPipe
│   ├── face_alignment.py       # Căn chỉnh trục khuôn mặt
│   ├── face_landmarks.py       # Điểm mốc khuôn mặt sinh trắc học
│   └── quality_checker.py      # Kiểm tra chất lượng ảnh (độ nét, ánh sáng, góc)
├── liveness/                # Chống giả mạo sinh trắc học
│   ├── liveness_manager.py     # Quản lý thử thách cử động khuôn mặt
│   ├── head_pose_detector.py   # Đo góc ngẩng/nghiêng/quay đầu
│   ├── blink_detector.py       # Nhận diện chớp mắt (EAR)
│   ├── mouth_detector.py       # Nhận diện mở miệng (MAR)
│   └── smile_detector.py       # Nhận diện nụ cười
├── robot/                   # Điều khiển & kết nối robot
│   ├── robot_connection.py     # Giám sát nhịp tim (Heartbeat) & kết nối Robot
│   ├── yanshee_client.py       # REST API client gửi lệnh motion / tts tới Robot
│   ├── robot_action_engine.py  # Điều phối hành động chào đón, TTS, cử chỉ
│   ├── action_queue.py         # Hàng đợi ưu tiên tránh xung đột lệnh
│   ├── robot_audio_stream.py   # Stream âm thanh từ Robot về PC
│   └── speech_engine.py        # TTS fallback trên máy tính cục bộ
├── voice/                   # Giọng nói tiếng Việt & Trí tuệ Nhân tạo
│   ├── voice_controller.py     # Thu âm và nhận diện giọng nói từ khóa nền
│   ├── gemini_ai_controller.py # Bộ não Gemini AI phân tích ngữ nghĩa tự nhiên
│   ├── robot_memory.py         # Nạp và tra cứu từ khóa cử chỉ robot
│   └── tts_engine.py           # Chuyển văn bản thành tiếng Việt (gTTS + Pygame + SSH)
├── gesture/                 # Điều khiển bằng cử chỉ tay
│   ├── gesture_bridge.py       # Cầu nối gửi lệnh gesture vào ActionQueue
│   └── cam_control.py          # Thuật toán MediaPipe nhận diện cử chỉ tay
├── dashboard/               # Giao diện Web Dashboard
│   ├── app.py                  # Máy chủ FastAPI + WebSocket
│   ├── websocket_manager.py    # Quản lý kết nối đẩy sự kiện realtime
│   ├── templates/              # HTML giao diện giám sát (index.html)
│   └── static/                 # CSS (style.css), JavaScript (app.js)
├── database/                # Khởi tạo SQLite
│   ├── db.py                   # Quản lý kết nối SQLAlchemy
│   ├── models.py               # Định nghĩa bảng Users và Embeddings
│   └── migrations.py           # Hỗ trợ nâng cấp cấu trúc database
├── data/                    # Dữ liệu hệ thống
│   ├── yanshee_faceid.db       # Cơ sở dữ liệu người dùng & vector khuôn mặt
│   └── robot_memory.json       # Từ điển lệnh giọng nói ánh xạ hành động
├── utils/                   # Tiện ích bổ trợ
│   ├── monitor.py              # Thu thập thông số phần cứng (CPU, RAM, Disk)
│   ├── encoding_utils.py       # Tiện ích mã hóa dữ liệu
│   ├── math_utils.py           # Tiện ích tính toán ma trận, vector
│   └── time_utils.py           # Tiện ích thời gian & timestamp
├── logs/                    # Quản lý nhật ký hoạt động
│   ├── logger.py               # Thiết lập định dạng loguru
│   └── system.log              # File nhật ký hoạt động hệ thống
└── tools/                   # Các công cụ kiểm tra độc lập
    ├── check_robot.py          # Kiểm tra kết nối và gửi lệnh thử tới Robot
    ├── check_camera.py         # Kiểm tra danh sách camera kết nối PC
    ├── check_tts.py            # Kiểm tra phát âm thanh TTS
    ├── check_db.py             # Kiểm tra nhanh số lượng user trong database
    ├── view_db.py              # Xem chi tiết danh sách user đã đăng ký
    ├── reset_embeddings.py     # Xóa và tạo lại vector khi đổi model
    ├── test_voice_mic.py       # Kiểm tra độ nhạy micro và nhận diện giọng nói
    ├── test_gemini_ai_controller.py # Kiểm tra kết nối 9Router / Gemini AI
    ├── test_dashboard_integration.py# Kiểm tra API tích hợp Dashboard
    ├── test_yanshee_camera.py  # Kiểm tra luồng MJPEG đầu robot
    ├── fake_user_verified.py   # Giả lập sự kiện người dùng phục vụ test
    ├── yanshee_mjpeg_streamer.py# Script stream camera trên robot
    └── install_streamer_service.sh # Cài service camera stream trên Robot
```

---

## 💻 PHẦN 3: YÊU CẦU HỆ THỐNG & CÀI ĐẶT

### 1. Yêu cầu môi trường
- **Hệ điều hành**: Windows 10/11, Ubuntu 20.04+, hoặc macOS.
- **Python**: Khuyến nghị phiên bản **3.10** hoặc **3.11** (64-bit).
- **Thiết bị**:
  - Microphone (thu âm lệnh giọng nói).
  - Loa máy tính / Loa Bluetooth hoặc Loa Robot Yanshee.
  - Webcam máy tính (nếu chạy chế độ độc lập) hoặc Robot Yanshee (nếu chạy điều khiển robot).
  - Khi dùng Robot, PC và Robot **phải kết nối chung mạng Wi-Fi/LAN**.

### 2. Các bước cài đặt trên Máy tính

1. **Mở Terminal tại thư mục dự án và kích hoạt môi trường ảo:**
   - Trên PowerShell (Windows):
     ```powershell
     .\activate_env.ps1
     ```
     *Hoặc thủ công:*
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```

2. **Cài đặt các gói thư viện phụ thuộc:**
   ```powershell
   pip install -r requirements.txt
   ```

---

## ⚙️ PHẦN 4: THIẾT LẬP CẤU HÌNH (`config.py`)

Tất cả cấu hình được quản lý tập trung trong file [`config.py`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/config.py):

| Nhóm tham số | Tên biến | Giá trị khuyên dùng | Chức năng |
| :--- | :--- | :--- | :--- |
| **Chế độ Camera** | `USE_WEBCAM` | `True` (webcam PC)<br>`False` (camera Robot) | Chọn nguồn camera cho hệ thống. |
| | `CAMERA_INDEX` | `0` | Chỉ số Webcam máy tính (0: camera tích hợp). |
| | `YANSHEE_CAMERA_ENABLED` | `False` (khi dùng webcam)<br>`True` (khi lấy stream Robot) | Bật/tắt kết nối luồng camera đầu robot. |
| **Kết nối Robot** | `ROBOT_ENABLED` | `True` | Bật/tắt tính năng kết nối robot. |
| | `ROBOT_IP` | `"10.66.12.75"` *(IP thực tế)* | Địa chỉ IP của Robot Yanshee trong mạng Wi-Fi. |
| | `ROBOT_PORT` | `9090` | Cổng REST API của Robot (OpenADK). |
| | `YANSHEE_IP` | `ROBOT_IP` | Tự động đồng bộ với `ROBOT_IP`. |
| **Nhận diện Mặt** | `FACE_SIMILARITY_THRESHOLD` | `0.88` | Ngưỡng Cosine Similarity xác nhận đúng người. |
| | `FACE_SIMILARITY_MARGIN` | `0.020` | Khoảng cách an toàn giữa người top 1 và top 2. |
| | `REQUIRED_CONSISTENT_FRAMES` | `5` | Số khung hình liên tiếp khớp để xác nhận danh tính. |
| | `LIVENESS_ENABLED` | `True` | Bật/tắt chống giả mạo khuôn mặt. |
| **Giọng nói & Loa** | `VOICE_ENABLED` | `True` | Bật/tắt nhận diện giọng nói tiếng Việt. |
| | `VN_TTS_ENABLED` | `True` | Bật/tắt phát âm phản hồi tiếng Việt. |
| | `AUDIO_OUTPUT_MODE` | `"BOTH"` | Phát song song cả Loa Robot và Loa Máy tính (`"BOTH"`, `"PC"`, `"ROBOT"`). |
| | `VOICE_MIC_INDEX` | `None` | `None` (dùng mic mặc định) hoặc số index micro cụ thể. |
| | `VOICE_LISTEN_TIMEOUT` | `5` | Thời gian chờ bắt đầu câu nói (giây). |
| | `VOICE_PHRASE_TIME_LIMIT` | `8` | Thời lượng tối đa cho một câu nói (giây). |
| **AI Gateway & LLM** | `_9ROUTER_HOST` | `"127.0.0.1"` | IP dịch vụ 9Router Gateway local. |
| | `_9ROUTER_PORT` | `20128` | Cổng kết nối 9Router Gateway. |
| | `LLM_MODEL` | `"gemini/gemini-3.5-flash-lite"` | Model AI điều khiển và trò chuyện. |
| | `LLM_API_KEY` | Key 9Router | Khóa xác thực kết nối 9Router. |
| | `GEMINI_API_KEY` | Key Google Gemini | Khóa dự phòng gọi thẳng Google Gemini khi 9Router offline. |
| | `LLM_CONNECT_TIMEOUT` | `5` | Thời gian chờ kết nối 9Router trước khi tự động Fallback. |
| **Cử chỉ tay** | `GESTURE_ENABLED` | `False` | Mặc định khởi động ở chế độ Face (có thể đổi on-the-fly qua Web/CLI). |

---

## 🚀 PHẦN 5: HƯỚNG DẪN VẬN HÀNH

### 1. Ba chế độ vận hành chính

#### 🔹 Chế độ A: Chạy độc lập trên máy tính (Không cần Robot)
Dùng khi phát triển, thuyết trình hoặc kiểm tra tính năng nhận diện, giọng nói, cử chỉ:
1. Mở [`config.py`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/config.py):
   ```python
   USE_WEBCAM = True
   YANSHEE_CAMERA_ENABLED = False
   AUDIO_OUTPUT_MODE = "PC"
   ```
2. Khởi chạy hệ thống:
   ```powershell
   python main.py
   ```
   *Hệ thống tự động sử dụng Webcam laptop và loa máy tính. Trạng thái robot tự chuyển `offline` mà không gây lỗi.*

#### 🔹 Chế độ B: Chạy đầy đủ kết nối với Robot Yanshee
1. Khởi động Robot Yanshee, kết nối Robot vào cùng mạng Wi-Fi với máy tính.
2. Kiểm tra IP của robot và điền vào [`config.py`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/config.py):
   ```python
   ROBOT_IP = "10.66.12.75"  # Thay bằng IP thực tế của Robot
   USE_WEBCAM = False
   YANSHEE_CAMERA_ENABLED = True
   AUDIO_OUTPUT_MODE = "BOTH"
   ```
3. Chạy công cụ kiểm tra kết nối nhanh:
   ```powershell
   python tools/check_robot.py
   ```
   *Màn hình hiện "Kết nối Robot thành công!", bạn đã sẵn sàng.*

#### 🔹 Chế độ C: Chạy chuyên biệt Trợ lý AI (Không cần mở Camera/FaceID)
Nếu bạn chỉ muốn trò chuyện, hỏi đáp hoặc ra lệnh bằng giọng nói:
```powershell
python run_ai.py
```
- Nhấn **1**: Chat bằng bàn phím (gõ câu hỏi, robot trả lời và cử động).
- Nhấn **2**: Nói trực tiếp qua Microphone máy tính.

---

### 2. Đăng ký Khuôn mặt Người dùng Mới

Trước khi bắt đầu nhận diện FaceID, hãy đăng ký khuôn mặt để robot lưu dữ liệu:
```powershell
python -m recognition.register_user --name "Nguyen Van A" --role Student
```
- Các vai trò (`--role`): `Admin`, `Teacher`, `Student`, `Guest`.
- Camera sẽ mở ra, bạn chỉ cần nhìn thẳng vào camera, quay nhẹ mặt để hệ thống tự động lưu 20 mẫu vector đặc trưng vào database.
- Cơ chế **Auto-Reload Watchdog** sẽ tự động nạp dữ liệu người mới ngay lập tức mà **không cần khởi động lại `main.py`**.

---

### 3. Khởi chạy Hệ thống Chính (`main.py`)

Chạy lệnh duy nhất trong terminal:
```powershell
python main.py
```
*(Hoặc vào thẳng chế độ AI: `python main.py --ai`)*

Sau khi khởi động, **mọi thao tác chuyển chế độ và vận hành đều có thể thực hiện trực tiếp trên Web Dashboard**.

---

### 4. Truy cập Giao diện Web Dashboard (Trung Tâm Điều Khiển)

Mở trình duyệt web và truy cập địa chỉ:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

Giao diện Web Dashboard tích hợp đầy đủ mọi chức năng vận hành:
1. **Chuyển chế độ hoạt động (Mode Control Bar)**:
   - **`Face Recognition (1)`**: Nhận diện khuôn mặt, chống giả mạo sinh trắc học và hiển thị khung nhận diện.
   - **`Gesture Control (2)`**: Giải phóng camera nhận diện, chuyển giao cho MediaPipe nhận diện cử chỉ tay (Like, Dislike, Vẫy tay, Ôm...).
   - **`Gemini AI (3)`**: Chế độ trò chuyện và điều khiển robot tự nhiên qua mô hình ngôn ngữ lớn Gemini / 9Router.
   - **`Dừng Hệ Thống (Shutdown)`**: Dừng an toàn toàn bộ luồng, camera, micro, kết nối robot và máy chủ từ giao diện web.
2. **Khung video trực tiếp (`/video_feed`)**:
   - Stream MJPEG tốc độ cao lấy trực tiếp từ `CameraManager`.
   - Lớp vẽ đồ họa (Canvas Overlay) thể hiện Bounding Box, tên người dùng, tỷ lệ nhận diện (`Confidence`) và trạng thái thử thách `Liveness`.
3. **Bảng điều khiển Robot trực tiếp (Robot Direct Motion)**:
   - Các nút cử động nhanh: Tiến (`Forward`), Lùi (`Backward`), Rẽ trái (`TurnLeft`), Rẽ phải (`TurnRight`), Chào (`RaiseRightHand`), Nhảy múa (`WakaWaka`), Ôm (`Hug`), Sút bóng (`Football_RKick`), Đứng nghiêm (`Reset`).
   - Lệnh được đưa trực tiếp vào `ActionQueue` có độ ưu tiên, xử lý an toàn không xung đột.
4. **Giọng nói, TTS Tiếng Việt & Bộ nhớ thông minh (Smart Memory)**:
   - Bật/Tắt thu âm micro (`Voice Controller`).
   - Ô nhập văn bản tiếng Việt và nút phát âm thanh TTS qua loa máy tính hoặc robot.
   - Form dạy từ khóa mới cho robot: chọn động tác và gõ từ mới để robot tự nạp vào [`data/robot_memory.json`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/data/robot_memory.json).
5. **Giám sát tài nguyên & Nhật ký sự kiện thời gian thực**:
   - Vòng tròn đo % CPU, RAM, Ổ đĩa, Camera FPS, độ trễ và thời gian hoạt động (`Uptime`).
   - Luồng log sự kiện thời gian thực đẩy qua WebSocket (`/ws`).

#### 🎮 Phương án kỹ thuật dự phòng (Terminal CLI):
Nếu thao tác trên terminal đang chạy `main.py`, bạn có thể gõ `1`/`face`, `2`/`gesture`, `3`/`ai` hoặc `quit`. Cả CLI và Dashboard đều gọi chung qua tầng điều phối [`mode_coordinator.py`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/mode_coordinator.py) đảm bảo đồng bộ 100%.

---

### 5. Điều khiển bằng Giọng nói Tiếng Việt

#### 🟢 Khi ở Chế độ 1 (Face) hoặc 2 (Gesture) — Dùng Từ khóa chuẩn:
Các lệnh mẫu được định nghĩa sẵn trong [`data/robot_memory.json`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/data/robot_memory.json):
- *"Chào bạn"* / *"Vẫy tay"* / *"Giơ tay"* → Robot thực hiện động tác `RaiseRightHand`.
- *"Nhảy đi"* / *"Nhảy múa"* / *"Quẩy lên"* → Robot thực hiện động tác `WakaWaka`.
- *"Đi thẳng"* / *"Tiến lên"* → Robot thực hiện động tác `Forward`.
- *"Lùi lại"* → Robot thực hiện động tác `Backward`.
- *"Rẽ trái"* / *"Rẽ phải"* → Robot rẽ hướng.
- *"Đứng yên"* / *"Dừng lại"* → Robot `Reset` về tư thế chuẩn.
- *"Hít đất"* / *"Chống đẩy"* → Robot thực hiện động tác `PushUp`.

#### 🧠 Khi ở Chế độ 3 (Gemini AI) — Trò chuyện & Hiểu ý định Tự nhiên:
Bạn có thể nói bất kỳ câu tự do nào, ví dụ:
- *"Chào mọi người đi em ơi"* → AI hiểu ý định chào và kích hoạt `RaiseRightHand`.
- *"Bạn nhảy một bài cho tôi xem nào"* → AI trả lời hào hứng và thực hiện `WakaWaka`.
- *"Hôm nay bạn thấy thế nào?"* → AI trò chuyện, đóng vai Robot Yanshee thông minh.

---

## 🛠️ PHẦN 6: CÔNG CỤ HỖ TRỢ KIỂM TRA ĐỘC LẬP (`tools/` & Scripts)

| Lệnh | Chức năng kiểm tra |
| :--- | :--- |
| `python tools/check_robot.py` | Kiểm tra kết nối mạng REST API tới robot và thử gửi 1 cử động. |
| `python tools/check_camera.py` | Quét và kiểm tra danh sách camera khả dụng trên máy tính. |
| `python tools/check_tts.py` | Kiểm tra giọng nói TTS phát trên loa máy tính và loa robot. |
| `python tools/view_db.py` | Xem danh sách tất cả người dùng và số vector đã lưu trong DB. |
| `python tools/reset_embeddings.py` | Xóa và tạo lại vector khi nâng cấp thuật toán trích xuất đặc trưng. |
| `python test_voice_mic.py` | Kiểm tra độ nhạy Micro và nhận diện câu nói tiếng Việt trong thời gian thực. |
| `python test_gemini_ai_controller.py` | Kiểm tra kết nối 9Router và cơ chế Fallback sang Google Gemini API. |
| `python run_ai.py` | Chạy nhanh chế độ AI độc lập (trò chuyện + điều khiển robot). |

---

## ❓ PHẦN 7: XỬ LÝ SỰ CỐ THƯỜNG GẶP (FAQ)

1. **Lỗi `ModuleNotFoundError: No module named 'pygame'`?**
   - Chạy lệnh cài đặt bổ sung: `pip install pygame` (hoặc `pip install -r requirements.txt`).
2. **Không có robot thì có chạy được nhận diện không?**
   - Hoàn toàn được! Đặt `USE_WEBCAM = True` và `YANSHEE_CAMERA_ENABLED = False` trong [`config.py`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/config.py), hệ thống sẽ chạy mượt mà trên webcam máy tính.
3. **Micro thu âm không nhạy hoặc không nhận lệnh?**
   - Chạy `python test_voice_mic.py` để kiểm tra độ nhạy. Hệ thống đã tối ưu `energy_threshold` cố định trong khoảng 150 - 350. Hãy đứng cách mic 0.5m – 1m và nói rõ ràng dứt khoát.
4. **9Router báo `ConnectionError`?**
   - Đảm bảo bạn đã mở một cửa sổ terminal và gõ `9router` để khởi động gateway.
   - Nếu không bật 9Router, hệ thống sẽ **tự động Fallback sang Google Gemini API** mà không làm gián đoạn robot.
5. **Loa robot bị hỏng hoặc chưa kết nối được loa?**
   - Trong [`config.py`](file:///c:/Users/LENOVO/YANSHEE_CONTROL-main/config.py), bạn có thể đổi `AUDIO_OUTPUT_MODE = "PC"` để âm thanh phát tức thì qua loa máy tính hoặc loa Bluetooth kết nối với máy tính.
6. **Robot không phản hồi lệnh khi đã kết nối Wi-Fi?**
   - Dùng lệnh `ping 10.66.12.75` trong terminal để kiểm tra kết nối thông mạng.
   - Chạy `python tools/check_robot.py` để xem mã phản hồi chi tiết từ robot.
