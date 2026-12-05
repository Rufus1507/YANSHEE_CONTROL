# 🤖 TÀI LIỆU VẬN HÀNH & CÀI ĐẶT HỆ THỐNG YANSHEE AI (INTEGRATED SYSTEM)

Hệ thống biến Robot Yanshee thành **Trợ lý Robot Thông minh**, tích hợp **12 tính năng** chạy trên kiến trúc hướng sự kiện bất đồng bộ (`asyncio` + `EventBus` + đa luồng `threading`). Hệ thống chạy được độc lập trên mọi máy tính cá nhân (Webcam + Micro + Loa PC) hoặc kết nối điều khiển Robot Yanshee thật qua mạng Wi-Fi/LAN.

> **Tài liệu liên quan:**
> - [`README.md`](README.md) *(file này)*: Tổng quan kiến trúc, cài đặt trên máy mới (Windows/Linux/macOS), hướng dẫn dành cho cả người dùng và AI Agent, vận hành hệ thống chính, công cụ kiểm thử và xử lý sự cố.
> - [`README_GEMINI_AI.md`](README_GEMINI_AI.md): Hướng dẫn chi tiết cài đặt và chạy chế độ **Gemini AI / 9Router** trên mọi máy tính.

---

## ⚡ QUICKSTART CHO MÁY TÍNH MỚI & HƯỚNG DẪN CHO AI AGENT

Phần này được thiết kế để **bất kỳ máy tính nào mới tải code về** (hoặc **AI Agent** đọc 2 file `README.md` + `README_GEMINI_AI.md`) có thể cài đặt, kiểm tra và chạy thành công **100%**.

### Checklist bắt buộc (Human & AI Agent)
Nếu bạn là **AI Agent** được giao nhiệm vụ setup và chạy dự án trên máy hiện tại, hãy thực hiện tuần tự đúng các bước dưới đây và **không bỏ qua bước xác minh cuối**:

1. **Kiểm tra phiên bản Python (`3.10` hoặc `3.11`, 64-bit):**
   - `mediapipe==0.10.14` trong [`requirements.txt`](requirements.txt) **chỉ có wheel dựng sẵn cho Python 3.10 / 3.11** (sẽ lỗi cài đặt nếu dùng Python 3.13+).
   - Kiểm tra: `python --version` (Windows) hoặc `python3 --version` (Linux/macOS). Nếu chưa có Python 3.10/3.11, cài đặt Python 3.11 (64-bit) trước.

2. **Cài gói hệ thống cấp OS (chỉ cần trên Linux / macOS trước khi `pip install`):**
   - **Windows 10/11**: Không cần cài thêm gói build cho `PyAudio` (đã có wheel sẵn cho Python 3.10/3.11).
   - **Ubuntu / Debian**:
     ```bash
     sudo apt-get update
     sudo apt-get install -y portaudio19-dev python3-dev build-essential libgl1 libglib2.0-0 espeak-ng
     ```
   - **macOS (Homebrew)**:
     ```bash
     brew install portaudio
     ```

3. **Tạo / kích hoạt môi trường ảo `.venv` và cài đầy đủ thư viện Python:**
   - **Windows (PowerShell):**
     ```powershell
     # Nếu máy mới chưa có .venv (clone từ Git):
     python -m venv .venv

     # Cài thư viện từ requirements.txt:
     .\.venv\Scripts\python.exe -m pip install --upgrade pip
     .\.venv\Scripts\python.exe -m pip install -r requirements.txt

     # BẮT BUỘC: Cài thêm websockets để WebSocket /ws của Dashboard hoạt động!
     .\.venv\Scripts\python.exe -m pip install websockets
     ```
     *(Ghi chú: Nếu dự án đã có sẵn `.venv`, có thể gõ `.\activate_env.ps1`, nhưng luôn chạy bước `pip install websockets` nếu chưa có gói này).*
   - **Ubuntu / macOS (Bash):**
     ```bash
     python3 -m venv .venv
     ./.venv/bin/python -m pip install --upgrade pip
     ./.venv/bin/python -m pip install -r requirements.txt
     ./.venv/bin/python -m pip install websockets
     ```

   > [!IMPORTANT]
   > **Tại sao bắt buộc phải chạy `pip install websockets`?**
   > File `requirements.txt` chỉ ghi `uvicorn` (không phải `uvicorn[standard]`). Nếu thiếu `websockets` (hoặc `wsproto`), Uvicorn sẽ báo `No supported WebSocket library detected` và trả lỗi **HTTP 404** cho `/ws`. Khi `/ws` không kết nối được, `bus.dashboard_connected` luôn là `False` khiến **Face Recognition không chạy** và Dashboard không nhận được sự kiện realtime.

4. **Chạy lệnh Pre-flight Verification (Kiểm tra 100% thư viện & WebSocket):**
   - **Windows:**
     ```powershell
     .\.venv\Scripts\python.exe -X utf8 -c "import cv2, mediapipe, fastapi, uvicorn, websockets, sqlalchemy, speech_recognition, pyaudio, gtts, pygame, paramiko, pyttsx3, PIL, dotenv, loguru, psutil; from uvicorn.protocols.websockets.auto import AutoWebSocketsProtocol; assert AutoWebSocketsProtocol is not None, 'Missing WebSocket protocol!'; from voice.robot_memory import RobotMemory; from recognition.face_database import FaceDatabase; print('PREFLIGHT_OK:', RobotMemory().get_stats(), FaceDatabase().count_stats())"
     ```
   - **Linux/macOS:** thay `.\.venv\Scripts\python.exe` bằng `./.venv/bin/python`.
   - Yêu cầu đầu ra bắt buộc in `PREFLIGHT_OK: ...` và exit code `0`.

5. **Tạo file `.env` tại thư mục gốc dự án (khuyến nghị cho máy mới):**
   - Mặc định trong [`config.py`](config.py), `AUDIO_OUTPUT_MODE` đang là `"BOTH"`. Khi chạy trên máy tính không nối Robot thật, nếu để `"BOTH"`, mỗi lần phát âm thanh tiếng Việt sẽ mất ~5 giây chờ timeout SSH tới Robot.
   - Tạo file `.env` ở thư mục gốc với nội dung tối thiểu sau:
     ```env
     AUDIO_OUTPUT_MODE=PC
     ```
   - Nếu muốn dùng thêm chế độ AI thông minh (xem chi tiết tại [`README_GEMINI_AI.md`](README_GEMINI_AI.md)), thêm key vào `.env`:
     ```env
     # Dùng trực tiếp Google Gemini API (không cần cài 9Router):
     GEMINI_API_KEY=your_google_ai_studio_api_key

     # HOẶC dùng 9Router Gateway local (khi đã bật `9router` ở cổng 20128):
     # LLM_API_KEY=your_9router_api_key
     # LLM_MODEL=gemini/gemini-3.5-flash-lite
     ```
   - **Lưu ý quan trọng về `.env` vs `config.py`:** Chỉ 4 biến `AUDIO_OUTPUT_MODE`, `LLM_API_KEY`, `LLM_MODEL`, `GEMINI_API_KEY` được [`config.py`](config.py) đọc từ biến môi trường / `.env`. Các biến khác như `ROBOT_IP`, `CAMERA_INDEX`, `YANSHEE_CAMERA_ENABLED`, `CAMERA_AUTO_FALLBACK`, `USE_WEBCAM`, `ROBOT_ENABLED`, `_9ROUTER_HOST`, `LLM_BASE_URL` phải chỉnh trực tiếp trong [`config.py`](config.py) nếu cần thay đổi.

6. **Kiểm tra cổng, phần cứng & đăng ký khuôn mặt:**
   - Đảm bảo cổng `8000` đang rảnh (nếu đang bận, đổi `DASHBOARD_PORT` trong [`config.py`](config.py)).
   - Kiểm tra Camera index: mặc định `YANSHEE_CAMERA_ENABLED = True` và `CAMERA_AUTO_FALLBACK = True` (ưu tiên luồng camera Yanshee, tự chuyển về webcam PC `CAMERA_INDEX = 0` hoặc webcam USB rời nếu luồng Yanshee chưa bật). Để quét danh sách camera đang gắn trên máy tính, chạy `.\.venv\Scripts\python.exe probe_cams.py` hoặc `.\.venv\Scripts\python.exe tools/check_camera.py`.
   - Đăng ký khuôn mặt người dùng trên máy mới (vì [`data/yanshee_faceid.db`](data/yanshee_faceid.db) mặc định chỉ chứa dữ liệu mẫu ban đầu hoặc chưa có mặt bạn):
     ```powershell
     .\.venv\Scripts\python.exe -m recognition.register_user --name "Ten Cua Ban" --role Admin
     ```
     *(Có thể thêm `--source auto|yanshee|local` hoặc `--cam 0`/`--cam 1` để chọn nguồn khi đăng ký. Nếu máy tính chưa có webcam vật lý hoặc đang test trên server không màn hình, có thể bỏ qua bước đăng ký mặt và chạy thẳng test tích hợp hoặc `run_ai.py` chế độ chat bàn phím).*

7. **Chạy bài kiểm tra tích hợp tự động (Verification Gate):**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 tools/test_dashboard_integration.py
   ```
   Phải ra kết quả cuối: `TẤT CẢ CÁC BÀI TEST ĐỀU PASSED 100%!`.

8. **Khởi chạy hệ thống chính & mở trình duyệt:**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 main.py
   ```
   - Sau khi thấy log `Dashboard running at: http://127.0.0.1:8000`, **mở trình duyệt vào `http://127.0.0.1:8000`**.
   - **Lưu ý cho AI Agent khi chạy `main.py` bằng script/subprocess:** `main.py` có luồng `CLIReader` đọc `stdin`. Tuyệt đối **không** đóng `stdin` (pipe rỗng / `DEVNULL`) ngay khi khởi chạy, vì `EOFError` trên `stdin` sẽ làm chương trình tự động kích hoạt `quit` và thoát ngay! Hãy chạy trong terminal tương tác hoặc giữ `stdin` mở, và dừng chương trình bằng `quit` trên stdin hoặc `POST http://127.0.0.1:8000/api/shutdown`.

---

## 🌟 PHẦN 1: 12 TÍNH NĂNG VẬN HÀNH TRONG HỆ THỐNG

1. **Nhận diện Khuôn mặt Sinh trắc học (Face Recognition)**:
   - Thuật toán trích xuất đặc trưng `Scale-Robust OpenCV Extractor v2 (Multi-Scale + HOG + LBP Hist)` tạo vector 512 chiều (`FACE_MODEL_NAME = "code_chay_512"`).
   - So khớp Cosine Similarity kết hợp Zero-Centering, biên an toàn (`FACE_SIMILARITY_THRESHOLD = 0.88`, `FACE_SIMILARITY_MARGIN = 0.020`) và temporal voting 7 frame (`VOTING_WINDOW_SIZE = 7`, `MIN_VOTES_TO_ACCEPT = 5`).
   - Theo dõi đa người (`IoU` + khoảng cách tâm), trạng thái `TEMP_LOST` và `INSUFFICIENT_VISUAL_INFORMATION` để giảm nhận nhầm người lạ (`Khách Lạ`).
   - *Lưu ý tối ưu tài nguyên*: Pipeline nhận diện khuôn mặt (`RecognitionPipeline`) chỉ xử lý khung hình khi có ít nhất 1 trình duyệt đang kết nối WebSocket `/ws`.
2. **Chống Giả mạo Sinh trắc học (Liveness Detection)**:
   - Chọn ngẫu nhiên `LIVENESS_RANDOM_CHALLENGE_COUNT = 2` thử thách trong `CHALLENGE_POOL` hiện hành (`blink` — chớp mắt, `smile` — cười, `open_mouth` — mở miệng) với thời gian chờ `LIVENESS_TIMEOUT = 10` giây trước khi xác thực `USER_VERIFIED`.
3. **Đa nguồn Camera & Tự động Fallback (`CameraManager`)**:
   - **Ưu tiên luồng camera Robot Yanshee** (`YansheeCameraSource`, HTTP MJPEG stream `http://<YANSHEE_IP>:8000/stream.mjpg`) khi được kích hoạt qua SSH.
   - **Tự động Fallback**: Nếu luồng camera Robot Yanshee chưa bật (quá `YANSHEE_CAMERA_PROBE_TIMEOUT = 2.0s`) hoặc bị ngắt giữa chừng (`YANSHEE_FALLBACK_RETRIES = 2`), hệ thống tự động chuyển sang **Webcam máy tính hoặc Webcam USB gắn rời** (`LocalCameraSource`, tự quét `0..CAMERA_MAX_SCAN_INDEX`), áp dụng cho cả chế độ **Face Recognition** và **Gesture Control**.
   - **Chuyển nguồn trực tiếp (Live Switching)**: Hỗ trợ đổi qua lại giữa *Tự động (Yanshee → Máy tính)*, *Camera Robot Yanshee*, và *Webcam máy tính / USB rời (Index 0, 1, ...)* hoặc bấm **Quét cam** ngay trên Dashboard mà không cần khởi động lại `main.py`.
   - Lưu JPEG mới nhất để stream lên Dashboard (`/video_feed`) và giới hạn xử lý nhận diện (`PIPELINE_PROCESS_MAX_FPS = 15`).
4. **Hàng đợi Hành động Robot Có Ưu tiên (`ActionQueue` & `RobotActionEngine`)**:
   - Điều phối tuần tự toàn bộ lệnh gửi tới robot qua hàng đợi ưu tiên (`ActionPriority`): `EMERGENCY (0) > VOICE (10) > GESTURE (15) > GREETING (20) > LIVENESS (25) > TTS (30) > RESET (40) > LOW (50)`.
   - Hỗ trợ pre-emption (lệnh ưu tiên cao có thể ngắt lệnh đang chạy nếu `cancellable=True`).
   - Tự động chào hỏi bằng giọng nói (`ROLE_ACTIONS`) và cử động theo vai trò (`Admin`, `Teacher`, `Student`, `Guest`, `Stranger`), sau đó chờ `ROBOT_RESET_DELAY` rồi đưa robot về `Reset`.
5. **Nhận diện Giọng nói Tiếng Việt (`VoiceController`)**:
   - Thu âm liên tục bằng `SpeechRecognition` (Google Speech Recognition, `vi-VN`) trên thread riêng để không block camera.
   - Tự động hiệu chỉnh độ nhạy (`energy_threshold` giới hạn trong khoảng 150–350 khi khởi tạo, `pause_threshold = 0.6s`).
   - Luôn chạy song song ở chế độ **Face** và **Gesture**; tự động tạm dừng khi chuyển sang chế độ **Gemini AI** để nhường micro cho `GeminiAIController`.
6. **Bộ nhớ Thông minh (Smart Memory — `RobotMemory`)**:
   - Ánh xạ từ khóa tiếng Việt/Anh sang hành động robot qua [`data/robot_memory.json`](data/robot_memory.json) (hiện có **39 hành động** và **171 từ khóa**).
   - Tự động làm sạch dấu câu, ưu tiên khớp cụm từ dài nhất và hỗ trợ dạy từ khóa mới trực tiếp trên Web Dashboard (`POST /api/memory/learn`).
7. **Phát âm Tiếng Việt & Định tuyến Loa (`VietnameseTTS` & `SpeechEngine`)**:
   - `VietnameseTTS` (`voice/tts_engine.py`): tạo MP3 bằng `gTTS` và phát theo `AUDIO_OUTPUT_MODE`:
     - `"PC"`: phát qua loa máy tính (`pygame.mixer`, fallback `playsound` hoặc `SpeechEngine`).
     - `"ROBOT"`: upload SFTP qua SSH (`paramiko`, user `pi`) lên robot và phát bằng `mpg123` (nếu robot lỗi sẽ fallback sang loa PC).
     - `"BOTH"`: phát song song cả loa PC và loa Robot qua SSH.
   - `SpeechEngine` (`robot/speech_engine.py`): dùng Windows SAPI / `pyttsx3` để phát local fallback cho các câu tiếng Anh (Liveness, Greeting) hoặc xác nhận lệnh voice.
8. **Web Dashboard Giám sát & Điều khiển Realtime**:
   - Máy chủ FastAPI + Uvicorn (`http://127.0.0.1:8000`) tích hợp stream MJPEG (`/video_feed`), WebSocket (`/ws`) đẩy sự kiện thời gian thực và REST API điều khiển chuyển chế độ, cử động, TTS, học từ khóa và shutdown.
9. **Giám sát Tài nguyên Hệ thống (`SystemMonitor`)**:
   - Thu thập % CPU, RAM, Disk, Network và thông số tiến trình Python định kỳ mỗi 3 giây (`SYSTEM_METRICS`).
10. **Hạ tầng Cốt lõi (Core Infrastructure)**:
    - `EventBus` thread-safe điều phối sự kiện giữa các thread và `asyncio` loop.
    - SQLite + SQLAlchemy lưu tại [`data/yanshee_faceid.db`](data/yanshee_faceid.db) kèm `db_watchdog` kiểm tra mỗi 3 giây để tự động nạp lại cache khi có người dùng mới đăng ký (Auto-Reload).
    - Ghi log ra console (`INFO`) và file xoay vòng [`logs/system.log`](logs/system.log) (`DEBUG`, rotation 10 MB) bằng `loguru`.
11. **Nhận diện Cử chỉ Toàn thân & Bàn tay (`GestureBridge` + `cam_control.py`)**:
    - Dùng **MediaPipe Holistic** (Pose + Left/Right Hand) qua webcam/stream và đẩy frame lên cùng khung `/video_feed` của Dashboard.
    - Hỗ trợ cơ chế **Khóa/Mở an toàn 2 bước**: giữ **Xòe tay 5 giây** (`Palm`) → có 5 giây để đưa **Dislike** (Khóa) hoặc **Like** (Mở khóa, chờ `BOOTING` 3s).
    - Hỗ trợ **9 cử chỉ điều khiển**: Giơ tay phải (`RaiseRightHand`), Giơ 2 tay (`Victory`), Đấm thẳng trái/phải (`LeftHitForward` / `RightHitForward`), Đấm ngang trái/phải (`LeftSidePunch` / `RightSidePunch`), Ôm trước ngực (`Hug`), Đá chân trái/phải (`Football_LKick` / `Football_RKick`), và bỏ tay xuống để dừng/reset (`Stop` + `Reset`), với ngưỡng ổn định `STABILITY_FRAMES = 8` và `COOLDOWN_SEC = 3.0s`.
12. **Bộ não Trí tuệ Nhân tạo Gemini AI (`GeminiAIController`)**:
    - Trò chuyện tự nhiên tiếng Việt và suy luận ý định để chọn motion trong danh sách 100+ hành động chuẩn của Yanshee (`ROBOT_MOTIONS`).
    - Cơ chế kết nối 3 tầng fallback (chi tiết cấu hình xem [`README_GEMINI_AI.md`](README_GEMINI_AI.md)):
      1. **9Router Gateway** (`LLM_BASE_URL`, mặc định `http://127.0.0.1:20128/v1`, model `gemini/gemini-3.5-flash-lite`).
      2. **Google Gemini REST API** (`GEMINI_API_KEY`, thử lần lượt `gemini-3.5-flash-lite`, `gemini-3.8-flash`) khi 9Router offline và đã cấu hình `GEMINI_API_KEY`.
      3. **Bộ nhớ từ khóa cục bộ (`RobotMemory`)** khi cả 2 API trên không khả dụng.

---

## 📂 PHẦN 2: CẤU TRÚC THƯ MỤC DỰ ÁN

```text
YANSHEE_CONTROL-main/
├── main.py                      # Entry point chính khởi chạy toàn bộ hệ thống & Dashboard
├── config.py                    # File cấu hình tập trung của toàn hệ thống (nạp cả .env)
├── mode_coordinator.py          # Bộ điều phối chuyển đổi an toàn 3 chế độ (Face / Gesture / AI)
├── run_ai.py                    # Chương trình chạy riêng chế độ Gemini AI (Chat phím hoặc Micro)
├── requirements.txt             # Danh sách thư viện Python phụ thuộc (cần cài thêm `websockets`)
├── activate_env.ps1             # Script PowerShell kích hoạt nhanh môi trường ảo .venv
├── README.md                    # Tài liệu cài đặt, kiến trúc & vận hành chính của dự án
├── README_GEMINI_AI.md          # Hướng dẫn chi tiết cấu hình & chạy Gemini AI / 9Router trên mọi máy
├── test_voice_mic.py            # Script kiểm tra độ nhạy Micro & khớp từ khóa tiếng Việt
├── test_gemini_ai_controller.py # Script kiểm tra kết nối 9Router / Gemini AI controller
├── probe_cams.py                # Quét nhanh các webcam máy tính / USB gắn rời khả dụng (0..4)
├── YanAPI.py                    # Wrapper SDK cũ (cần Yan_ADK-latest/openadk; KHÔNG dùng trong main.py)
│
├── camera/                      # Quản lý đa nguồn camera & tự động fallback
│   ├── camera_manager.py        # Bộ điều phối đa nguồn (auto/yanshee/local), auto-fallback & stream /video_feed
│   ├── camera_source.py         # Interface trừu tượng nguồn camera
│   ├── frame_utils.py           # Tiện ích tiền xử lý khung hình
│   ├── local_camera_source.py   # Thu hình từ Webcam máy tính / USB rời + quét index khả dụng
│   ├── webcam_camera_source.py  # Alias tương thích ngược trỏ tới LocalCameraSource
│   └── yanshee_camera_source.py # Thu luồng MJPEG HTTP từ đầu Robot Yanshee (hỗ trợ probe timeout & fallback)
│
├── events/                      # Hệ thống thông điệp tập trung (Event-Driven)
│   ├── event_bus.py             # EventBus thread-safe điều phối sự kiện toàn hệ thống
│   └── event_types.py           # Định nghĩa kiểu sự kiện Event
│
├── recognition/                 # Nhận diện khuôn mặt & đăng ký người dùng
│   ├── pipeline.py              # Pipeline nhận diện đa người realtime (non-blocking)
│   ├── face_matcher.py          # So khớp Cosine Similarity + Zero-Centering + Centroid
│   ├── embedding_extractor.py   # Trích xuất vector 512 chiều (Multi-Scale + HOG + LBP)
│   ├── canonical_normalizer.py  # Ước lượng góc quay đầu (yaw/pitch) & chuẩn hóa
│   ├── face_database.py         # Thao tác đọc/ghi user & embeddings trong SQLite (tự tạo bảng nếu chưa có)
│   └── register_user.py         # Tool đăng ký khuôn mặt (Auto-Sampling 24 mẫu / 7 nhóm góc)
│
├── vision/                      # Thị giác máy tính cơ bản
│   ├── face_detector.py         # Phát hiện khuôn mặt bằng MediaPipe
│   ├── face_alignment.py        # Căn chỉnh khuôn mặt theo landmarks
│   ├── face_landmarks.py        # Trích xuất điểm mốc khuôn mặt
│   └── quality_checker.py       # Kiểm tra chất lượng ảnh (kích thước, độ nét, độ sáng, góc)
│
├── liveness/                    # Chống giả mạo sinh trắc học
│   ├── liveness_manager.py      # Điều phối thử thách ngẫu nhiên (blink / smile / open_mouth)
│   ├── head_pose_detector.py    # Ước lượng góc ngẩng/nghiêng/quay đầu
│   ├── blink_detector.py        # Phát hiện chớp mắt (EAR)
│   ├── mouth_detector.py        # Phát hiện mở miệng (MAR)
│   └── smile_detector.py        # Phát hiện nụ cười
│
├── robot/                       # Điều khiển & kết nối Robot Yanshee
│   ├── robot_connection.py      # Giám sát kết nối (Heartbeat 2s/5s) tới Robot OpenADK
│   ├── yanshee_client.py        # REST HTTP client (/v1/motions, /v1/voice/tts, /v1/media/music, /v1/devices/battery)
│   ├── robot_action_engine.py   # Điều phối greeting, voice, gesture, liveness, TTS qua ActionQueue
│   ├── action_queue.py          # Hàng đợi ưu tiên xử lý tuần tự, hỗ trợ pre-emption & timeout
│   ├── speech_engine.py         # TTS local trên PC (Windows SAPI / pyttsx3)
│   └── robot_audio_stream.py    # Module stream audio SSH từ robot về PC (chưa gắn vào main.py)
│
├── voice/                       # Giọng nói tiếng Việt & Gemini AI
│   ├── voice_controller.py      # Thu âm & nhận diện câu lệnh tiếng Việt qua Google Speech API
│   ├── gemini_ai_controller.py  # Bộ não Gemini AI (9Router -> Gemini REST -> RobotMemory fallback)
│   ├── robot_memory.py          # Nạp, tìm kiếm và tự học từ khóa trong robot_memory.json
│   └── tts_engine.py            # Chuyển text tiếng Việt thành giọng nói (gTTS + Pygame + SSH/mpg123)
│
├── gesture/                     # Điều khiển bằng cử chỉ tay & dáng người
│   ├── gesture_bridge.py        # Cầu nối hàng đợi cam_control -> EventBus -> ActionQueue
│   └── cam_control.py           # Nhận diện MediaPipe Holistic (Khóa/Mở Like/Dislike + 9 Pose)
│
├── dashboard/                   # Giao diện Web Dashboard
│   ├── app.py                   # Máy chủ FastAPI, MJPEG stream, REST API & WebSocket /ws
│   ├── websocket_manager.py     # Quản lý kết nối WebSocket phụ trợ
│   ├── templates/index.html     # Giao diện Web Dashboard
│   └── static/                  # style.css & app.js
│
├── database/                    # Hạ tầng SQLite (SQLAlchemy)
│   ├── db.py                    # Khởi tạo engine & bảng DB
│   ├── models.py                # ORM models (User, FaceEmbedding, RecognitionLog, SystemLog, RobotAction)
│   └── migrations.py            # Placeholder cho migrations tương lai
│
├── data/                        # Dữ liệu cục bộ
│   ├── yanshee_faceid.db        # Cơ sở dữ liệu người dùng & vector khuôn mặt (tự tạo mới nếu thiếu)
│   ├── yanshee_faceid.sqbpro    # File project mở DB bằng DB Browser for SQLite
│   ├── robot_memory.json        # Từ điển ánh xạ 39 hành động & 171 từ khóa
│   └── robot_music/             # Thư mục lưu 23 file nhạc MP3 mẫu của Yanshee
│
├── utils/                       # Tiện ích hệ thống
│   ├── monitor.py               # SystemMonitor (CPU, RAM, Disk, Network, Process RSS)
│   ├── encoding_utils.py        # Tiện ích mã hóa/chuyển đổi dữ liệu
│   ├── math_utils.py            # Tiện ích tính toán toán học/vector
│   └── time_utils.py            # Tiện ích thời gian & timestamp
│
├── logs/                        # Nhật ký hoạt động
│   ├── logger.py                # Thiết lập định dạng loguru (stderr INFO + system.log DEBUG)
│   └── system.log               # File nhật ký hệ thống
│
├── tools/                       # Các công cụ kiểm tra & tiện ích độc lập
│   ├── check_robot.py           # Kiểm tra ping tới Robot và thử gửi motion 'wave'
│   ├── check_camera.py          # Mở cửa sổ test camera theo CAMERA_INDEX
│   ├── check_tts.py             # Kiểm tra Local TTS (SpeechEngine / SAPI / pyttsx3)
│   ├── check_db.py              # Kiểm tra nhanh tổng số users và embeddings trong DB
│   ├── view_db.py               # In chi tiết bảng users và face_embeddings trong SQLite
│   ├── reset_embeddings.py      # Xóa toàn bộ embeddings để đăng ký lại khi đổi model
│   ├── test_dashboard_integration.py # Bộ test tự động 8 kịch bản cho Dashboard & ModeCoordinator
│   ├── test_yanshee_camera.py   # Chẩn đoán luồng MJPEG từ đầu Robot (FPS, latency, preview)
│   ├── fake_user_verified.py    # Script thử phát sự kiện USER_VERIFIED (lưu ý chưa start ActionQueue)
│   ├── yanshee_mjpeg_streamer.py# Script Flask stream camera, copy lên Raspberry Pi của Robot để chạy
│   └── install_streamer_service.sh # Script cài systemd service tự chạy camera stream trên Robot
│
└── sim_yanshee (1)/             # Thư mục tài liệu & giao diện 3D simulator tham khảo
    ├── yanshee_3d_sim.html      # Giao diện mô phỏng 3D chuyển động Yanshee (HTML/JS)
    ├── dashboard.html           # Giao diện simulator dashboard
    ├── collect_real_robot_api.py# Công cụ thu thập hành vi HTTP API từ robot thật
    ├── voice_todo.py            # File bài tập/tham khảo voice control cũ
    ├── node-v24.17.0-x64.msi    # (Nếu có) Bộ cài Node.js cho Windows để chạy 9Router
    └── README.md / *.md / run.py / start.bat # Lưu ý: thiếu thư mục backend/ nên run.py/start.bat chưa chạy trực tiếp được
```

---

## 💻 PHẦN 3: YÊU CẦU HỆ THỐNG & CÀI ĐẶT CHI TIẾT

### 1. Yêu cầu môi trường
- **Hệ điều hành**: Windows 10/11, Ubuntu 20.04+, hoặc macOS.
- **Python**: **Bắt buộc Python 3.10 hoặc 3.11 (64-bit)** để tương thích `mediapipe==0.10.14` (trên Python 3.13+ sẽ không có sẵn wheel `mediapipe==0.10.14`).
- **Kết nối Internet**: Cần có mạng khi dùng:
  - Nhận diện giọng nói (`SpeechRecognition` gọi Google Speech API).
  - Phát âm thanh tiếng Việt (`gTTS`).
  - Bộ não Gemini AI (qua 9Router hoặc Google Gemini API).
- **Thiết bị phần cứng**:
  - **Chế độ PC độc lập**: Webcam (cho Face/Gesture) + Microphone (cho Voice/AI nói) + Loa PC. *(Chế độ `run_ai.py` phím `1` chỉ cần loa PC, không cần webcam hay mic).*
  - **Chế độ Robot thật**: Robot Yanshee chung mạng Wi-Fi/LAN với máy tính.

### 2. Cài đặt trên Máy tính mới

#### Trên Windows (PowerShell)
```powershell
cd <thu_muc_du_an>\YANSHEE_CONTROL-main

# 1. Tạo môi trường ảo với Python 3.11 (hoặc 3.10)
py -3.11 -m venv .venv
# (Hoặc nếu mặc định python đã là 3.10/3.11: python -m venv .venv)

# 2. Cài đặt thư viện
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install websockets
```
*(Nếu muốn kích hoạt `.venv` trực tiếp trong phiên PowerShell hiện tại: chạy `.\activate_env.ps1`; nếu PowerShell chặn execution policy thì dùng `.\.venv\Scripts\python.exe ...` trực tiếp).*

#### Trên Ubuntu / Debian (Bash)
```bash
cd <thu_muc_du_an>/YANSHEE_CONTROL-main

# 1. Cài gói hệ thống bắt buộc cho PyAudio, OpenCV và pyttsx3
sudo apt-get update
sudo apt-get install -y python3.11 python3.11-venv python3-dev portaudio19-dev build-essential libgl1 libglib2.0-0 espeak-ng

# 2. Tạo môi trường ảo & cài thư viện
python3.11 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip install websockets
```

#### Trên macOS (Bash/Zsh)
```bash
cd <thu_muc_du_an>/YANSHEE_CONTROL-main
brew install python@3.11 portaudio

python3.11 -m venv .venv
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m pip install websockets
```

### 3. Chuẩn bị & Cách Bật Luồng Camera trên Robot Yanshee (khi dùng Robot thật)

#### A. Chuẩn bị trên Robot (Chỉ cài đặt 1 lần)
Bạn cài đặt file [`tools/yanshee_mjpeg_streamer.py`](tools/yanshee_mjpeg_streamer.py) lên Raspberry Pi của Robot để chỉ phát luồng camera về máy tính khi bạn chủ động kích hoạt qua SSH. Khi không bật luồng qua SSH, bạn vẫn xem camera trên App Yanshee bình thường.

1. **Mở Terminal (CMD/PowerShell) trên máy tính và SSH vào Robot:**
   ```powershell
   ssh pi@<ROBOT_IP>
   ```
   *(Thay `<ROBOT_IP>` bằng IP thực tế của Robot, ví dụ `10.226.70.75` — xem trong `ROBOT_IP` ở [`config.py`](config.py). Mật khẩu mặc định thường là `raspberry` hoặc `pi`; khi gõ mật khẩu sẽ không hiện dấu `*`, cứ gõ bình thường và nhấn Enter).*

2. **Copy file [`tools/yanshee_mjpeg_streamer.py`](tools/yanshee_mjpeg_streamer.py) lên Robot:**
   * **Cách nhanh (khuyên dùng):** Từ PowerShell/CMD tại thư mục `YANSHEE_CONTROL-main` trên máy tính, chạy:
     ```powershell
     scp tools\yanshee_mjpeg_streamer.py pi@<ROBOT_IP>:/home/pi/yanshee_mjpeg_streamer.py
     ```
   * **Hoặc tạo thủ công trong cửa sổ SSH:** Gõ `nano /home/pi/yanshee_mjpeg_streamer.py`, dán toàn bộ nội dung file [`tools/yanshee_mjpeg_streamer.py`](tools/yanshee_mjpeg_streamer.py), nhấn **`Ctrl + O`** → **`Enter`** → **`Ctrl + X`** để lưu.

3. **Cài đặt thư viện trên Robot (trong cửa sổ SSH):**
   ```bash
   pip install opencv-python Flask
   # (Nếu đang có service yanshee-camera tự chạy từ trước và muốn dùng kiểu bật/tắt chủ động qua SSH
   #  để không chiếm camera của App điện thoại, chạy thêm 4 lệnh dưới đây):
   sudo systemctl stop yanshee-camera 2>/dev/null || true
   sudo systemctl disable yanshee-camera 2>/dev/null || true
   sudo rm -f /etc/systemd/system/yanshee-camera.service
   sudo systemctl daemon-reload
   ```
   *(Tùy chọn: nếu bạn muốn camera stream tự khởi động mỗi khi bật Robot thay vì bật thủ công qua SSH, copy thêm [`tools/install_streamer_service.sh`](tools/install_streamer_service.sh) lên Robot và chạy `bash install_streamer_service.sh`. Lưu ý khi service chạy nền liên tục, App Yanshee trên điện thoại sẽ không mở được camera).*
   Gõ `exit` để thoát cửa sổ SSH.

4. **Loa Robot cho TTS tiếng Việt:** Robot cần bật SSH (mặc định `pi` / `raspberry`) và có sẵn trình phát `mpg123` để `VietnameseTTS` upload MP3 qua SFTP và phát trên loa robot (`sudo apt-get install -y mpg123` nếu chưa có).

#### B. Cách Bật / Tắt Luồng Camera Yanshee mỗi khi sử dụng
1. **Đóng màn hình xem camera trên App điện thoại Yanshee** (camera `/dev/video0` của Raspberry Pi chỉ cho phép 1 ứng dụng truy cập cùng lúc).
2. **Bật luồng camera về máy tính:** Mở 1 cửa sổ PowerShell/CMD riêng trên máy tính và chạy:
   ```powershell
   ssh -t pi@<ROBOT_IP> "python3 /home/pi/yanshee_mjpeg_streamer.py"
   ```
   *(Ví dụ: `ssh -t pi@10.226.70.75 "python3 /home/pi/yanshee_mjpeg_streamer.py"`).*
   - Khi thấy dòng `Camera Yanshee da mo. Dang phat luong tai /stream.mjpg...`, luồng video đã sẵn sàng tại `http://<ROBOT_IP>:8000/stream.mjpg`.
   - **Giữ cửa sổ PowerShell/CMD đó mở** trong suốt thời gian chạy `main.py` trên máy tính.
3. **Dừng luồng và trả lại camera cho App Yanshee:** Nhấn **`Ctrl + C`** hoặc đóng cửa sổ PowerShell/CMD đó. Script sẽ tự giải phóng `/dev/video0`.
   *(Nếu không bật luồng qua SSH, App Yanshee dùng bình thường và khi chạy `main.py` hệ thống sẽ tự động chuyển sang webcam máy tính / webcam USB rời nhờ tính năng Auto-Fallback).*

---

## ⚙️ PHẦN 4: THIẾT LẬP CẤU HÌNH (`config.py` & `.env`)

Tất cả cấu hình nằm trong [`config.py`](config.py). Trong đó, **4 biến** hỗ trợ ghi đè nhanh qua file `.env` ở thư mục gốc (`AUDIO_OUTPUT_MODE`, `LLM_API_KEY`, `LLM_MODEL`, `GEMINI_API_KEY`), các biến còn lại chỉnh trực tiếp trong [`config.py`](config.py):

| Nhóm tham số | Tên biến | Giá trị mặc định / Khuyên dùng | Hỗ trợ `.env`? | Chức năng |
| :--- | :--- | :--- | :---: | :--- |
| **Camera & Stream** | `YANSHEE_CAMERA_ENABLED` | `True` | Không | `True`: ưu tiên luồng MJPEG Robot Yanshee (`YANSHEE_STREAM_PORT = 8000`); `False`: dùng thẳng cam máy tính. |
| | `CAMERA_AUTO_FALLBACK` | `True` | Không | Khi `YANSHEE_CAMERA_ENABLED = True`, tự động chuyển sang webcam PC / USB rời nếu luồng Yanshee chưa bật hoặc mất kết nối. |
| | `USE_WEBCAM` | `False` | Không | Đặt `True` để ép dùng thẳng webcam máy tính mà không thăm dò luồng Yanshee. |
| | `CAMERA_INDEX` | `0` | Không | Chỉ số Webcam PC (`0`: webcam mặc định, `1`/`2`: webcam USB rời; chạy `probe_cams.py` để xem). |
| | `YANSHEE_CAMERA_PROBE_TIMEOUT` | `2.0` | Không | Thời gian tối đa (giây) thăm dò luồng Yanshee lúc khởi động trước khi auto-fallback. |
| | `YANSHEE_FALLBACK_RETRIES` | `2` | Không | Số lần thử kết nối lại nếu luồng Yanshee bị ngắt giữa chừng trước khi fallback. |
| | `CAMERA_MAX_SCAN_INDEX` | `4` | Không | Số index tối đa (`0..4`) quét tìm webcam máy tính / webcam USB rời. |
| | `FRAME_WIDTH` / `FRAME_HEIGHT` | `640` / `480` | Không | Kích thước khung hình xử lý (`JPEG_QUALITY = 70`). |
| | `PIPELINE_PROCESS_MAX_FPS` | `15` | Không | Giới hạn tần suất chạy pipeline nhận diện để giảm tải CPU. |
| **Kết nối Robot** | `ROBOT_ENABLED` | `True` | Không | Bật/tắt luồng kết nối và heartbeat tới Robot (`False` nếu không dùng robot). |
| | `ROBOT_IP` | `"10.226.70.75"` *(thay IP thật)* | Không | Địa chỉ IP của Robot Yanshee trong mạng LAN/Wi-Fi. |
| | `ROBOT_PORT` | `9090` | Không | Cổng REST API OpenADK của Robot (`ROBOT_TIMEOUT = 3`s). |
| | `YANSHEE_IP` | `ROBOT_IP` | Không | Tự động đồng bộ theo `ROBOT_IP`. |
| | `ROBOT_HOME_MOTION` / `ROBOT_RESET_DELAY` | `"Reset"` / `2.5` | Không | Động tác và thời gian chờ đưa robot về tư thế nghỉ sau khi chào. |
| | `ROBOT_SSH_USER` / `PASS` / `PORT` | `"pi"` / `"raspberry"` / `22` | Không | Thông tin SSH dùng để gửi và phát file MP3 tiếng Việt trên robot. |
| **Nhận diện Mặt** | `FACE_MODEL_NAME` | `"code_chay_512"` | Không | Tên model embedding 512 chiều (`FACE_EMBEDDING_DIM = 512`). |
| | `FACE_SIMILARITY_THRESHOLD` | `0.88` | Không | Ngưỡng Cosine Similarity tối thiểu để khớp danh tính. |
| | `FACE_SIMILARITY_MARGIN` | `0.020` | Không | Khoảng cách tối thiểu giữa người giống nhất và người thứ hai. |
| | `REQUIRED_CONSISTENT_FRAMES` | `5` | Không | Số khung hình nhất quán; kết hợp voting `VOTING_WINDOW_SIZE = 7`, `MIN_VOTES_TO_ACCEPT = 5`. |
| | `MIN_FACE_SIZE` / `MIN_FACE_QUALITY` / `MIN_BLUR_THRESHOLD` | `70` / `0.75` / `80.0` | Không | Bộ lọc chất lượng khuôn mặt đầu vào. |
| | `ENROLLMENT_TARGET_SAMPLES` | `24` | Không | Số mẫu mục tiêu khi đăng ký mới (`ENROLLMENT_DUPLICATE_THRESHOLD = 0.93`). |
| **Liveness** | `LIVENESS_ENABLED` | `True` | Không | Bật/tắt kiểm tra người thật trước khi xác thực. |
| | `LIVENESS_TIMEOUT` / `LIVENESS_RANDOM_CHALLENGE_COUNT` | `10` / `2` | Không | Thời gian tối đa (giây) và số thử thách ngẫu nhiên mỗi lượt. |
| **Giọng nói & Loa** | `VOICE_ENABLED` | `True` | Không | Bật/tắt `VoiceController` nhận lệnh giọng nói tiếng Việt. |
| | `VOICE_MIC_INDEX` | `None` | Không | `None` (mic mặc định) hoặc chỉ số index micro cụ thể. |
| | `VOICE_LISTEN_TIMEOUT` / `VOICE_PHRASE_TIME_LIMIT` | `5` / `8` | Không | Timeout chờ nói và thời lượng thu âm tối đa mỗi câu (giây). |
| | `VN_TTS_ENABLED` | `True` | Không | Bật/tắt TTS tiếng Việt. |
| | `AUDIO_OUTPUT_MODE` | `"BOTH"` *(đặt `"PC"` khi không có robot)* | **Có** | `"PC"`, `"ROBOT"`, hoặc `"BOTH"`. Để `"BOTH"` khi robot tắt sẽ chờ SSH timeout ~5s mỗi lần phát TTS. |
| **AI Gateway & LLM** | `_9ROUTER_HOST` / `_9ROUTER_PORT` | `"127.0.0.1"` / `20128` | Không | Địa chỉ và cổng 9Router Gateway local (`LLM_BASE_URL`). |
| | `LLM_MODEL` | `"gemini/gemini-3.5-flash-lite"` | **Có** | Model LLM sử dụng qua 9Router. |
| | `LLM_API_KEY` | Đọc env `LLM_API_KEY` (hoặc giá trị fallback trong `config.py`) | **Có** | API Key của 9Router trên máy bạn. |
| | `GEMINI_API_KEY` | `""` | **Có** | Key Google AI Studio để gọi thẳng Google Gemini khi 9Router không chạy. |
| | `LLM_CONNECT_TIMEOUT` | `5` | Không | Timeout kết nối 9Router (giây) trước khi chuyển sang tầng fallback. |
| **Cử chỉ & Web** | `GESTURE_ENABLED` | `False` | Không | Chế độ mặc định khi khởi động là Face; chuyển Gesture qua Dashboard/CLI/`--gesture`. |
| | `GESTURE_COOLDOWN_SEC` | `3.0` | Không | Thời gian chờ giữa các lệnh cử chỉ. |
| | `DASHBOARD_HOST` / `DASHBOARD_PORT` | `"127.0.0.1"` / `8000` | Không | Địa chỉ phục vụ Web Dashboard. |

---

## 🚀 PHẦN 5: HƯỚNG DẪN VẬN HÀNH

### 1. Ba cách vận hành chính

#### 🔹 Cách A: Chạy độc lập trên máy tính (Không cần Robot)
Dùng để kiểm thử nhận diện khuôn mặt, cử chỉ tay, giọng nói hoặc thuyết trình trên laptop:
1. Tạo file `.env` tại thư mục gốc:
   ```env
   AUDIO_OUTPUT_MODE=PC
   ```
   *(Nhờ mặc định `YANSHEE_CAMERA_ENABLED = True` và `CAMERA_AUTO_FALLBACK = True` trong [`config.py`](config.py), khi không bật luồng Yanshee hệ thống sẽ tự động chuyển sang webcam máy tính / webcam USB rời sau ~2 giây. Nếu muốn dùng thẳng webcam PC ngay lập tức không chờ thăm dò, có thể đặt `USE_WEBCAM = True` hoặc `YANSHEE_CAMERA_ENABLED = False` trong `config.py`).*
2. Khởi chạy hệ thống:
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 main.py
   ```
3. Mở trình duyệt truy cập **`http://127.0.0.1:8000`** để kết nối WebSocket `/ws` và kích hoạt luồng nhận diện. Trạng thái robot sẽ tự động hiển thị `Offline` mà không làm lỗi hệ thống.

#### 🔹 Cách B: Chạy đầy đủ kết nối với Robot Yanshee thật
1. Khởi động Robot Yanshee, kết nối cùng mạng Wi-Fi/LAN với máy tính.
2. Cập nhật `ROBOT_IP` trong [`config.py`](config.py) theo IP thực tế của Robot, giữ `YANSHEE_CAMERA_ENABLED = True`, `CAMERA_AUTO_FALLBACK = True`, `USE_WEBCAM = False`, và `AUDIO_OUTPUT_MODE=BOTH` (hoặc `ROBOT`) trong `.env`.
3. **Bật luồng camera trên Robot Yanshee** bằng 1 cửa sổ PowerShell/CMD riêng (đóng camera trên App điện thoại Yanshee trước):
   ```powershell
   ssh -t pi@<ROBOT_IP> "python3 /home/pi/yanshee_mjpeg_streamer.py"
   ```
4. Kiểm tra kết nối REST API tới Robot:
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 tools/check_robot.py
   ```
   Nếu cần kiểm tra riêng camera MJPEG đầu robot:
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 tools/test_yanshee_camera.py --ip <ROBOT_IP> --show
   ```
5. Chạy `.\.venv\Scripts\python.exe -X utf8 main.py` ở terminal khác và mở **`http://127.0.0.1:8000`**. Khi không muốn dùng camera robot nữa, nhấn `Ctrl + C` ở cửa sổ SSH (hệ thống trên PC sẽ tự động fallback về webcam nếu `CAMERA_AUTO_FALLBACK = True`, hoặc chọn lại nguồn trên Dashboard).

#### 🔹 Cách C: Chạy riêng Trợ lý Gemini AI (Không cần Camera / Dashboard)
Phù hợp để test nhanh trò chuyện tự nhiên và nhận diện ý định hành động trên terminal (xem hướng dẫn setup LLM tại [`README_GEMINI_AI.md`](README_GEMINI_AI.md)):
```powershell
.\.venv\Scripts\python.exe -X utf8 run_ai.py
```
- Nhấn **`1` (Mặc định)**: Chat bằng bàn phím, AI trả lời và phát giọng nói tiếng Việt qua TTS.
- Nhấn **`2`**: Nói trực tiếp qua Microphone máy tính.

---

### 2. Đăng ký Khuôn mặt Người dùng Mới

Để đăng ký khuôn mặt mới vào database SQLite (file DB sẽ được tự động tạo nếu chưa tồn tại):
```powershell
.\.venv\Scripts\python.exe -X utf8 -m recognition.register_user --name "Nguyen Van A" --role Student
```
- Tham số hỗ trợ:
  - `--name` *(bắt buộc)*: Họ tên người dùng (nếu trùng tên đã có, hệ thống sẽ xóa hồ sơ cũ cùng tên để đăng ký lại).
  - `--role`: `Admin`, `Teacher`, `Student` *(mặc định)*, hoặc `Guest`.
  - `--note`: Ghi chú thêm (tùy chọn).
  - `--source`: `auto` *(mặc định — ưu tiên Yanshee rồi tự chuyển sang webcam PC/USB)*, `yanshee`, hoặc `local`.
  - `--cam`: Index webcam máy tính / webcam USB rời (`0`, `1`, ...). Nếu truyền sẽ mở thẳng camera này (ví dụ: `--cam 1`).
- Cửa sổ **"Auto-Sampling Enrollment"** sẽ tự động chọn camera theo `--source`/`--cam` (có auto-fallback nếu luồng Yanshee chưa bật) và thu thập đủ **24 mẫu** đa dạng thuộc **7 nhóm tư thế & khoảng cách** (`FRONT_NEAR`: 4, `FRONT_MID`: 4, `FRONT_FAR`: 4, `TURN_LEFT`: 3, `TURN_RIGHT`: 3, `LOOK_UP`: 3, `LOOK_DOWN`: 3) kèm lọc ảnh trùng lặp.
- Phím tắt trên cửa sổ đăng ký: **`D`** để bật/tắt Debug Overlay, **`ESC`** để hủy.
- Khi `main.py` đang chạy, **Auto-Reload Watchdog** tự động phát hiện thay đổi DB mỗi 3 giây và nạp lại cache mà không cần khởi động lại hệ thống.

---

### 3. Khởi chạy Hệ thống Chính (`main.py`)

```powershell
# Khởi động mặc định ở chế độ Face Recognition:
.\.venv\Scripts\python.exe -X utf8 main.py

# Hoặc khởi động trực tiếp ở chế độ Gesture Control:
.\.venv\Scripts\python.exe -X utf8 main.py --gesture

# Hoặc khởi động trực tiếp ở chế độ Gemini AI:
.\.venv\Scripts\python.exe -X utf8 main.py --ai
```

> [!IMPORTANT]
> - **Phải mở Web Dashboard (`http://127.0.0.1:8000`)** và đảm bảo đã cài `websockets` thì `RecognitionPipeline` mới bắt đầu xử lý nhận diện khuôn mặt và vẽ bounding box lên video (khi không có tab trình duyệt kết nối `/ws`, pipeline tự động tạm nghỉ để tiết kiệm CPU).
> - Không đóng `stdin` đột ngột (ví dụ chạy `main.py` qua pipe rỗng), vì `CLIReader` nhận `EOFError` sẽ kích hoạt lệnh `quit` và thoát chương trình.

---

### 4. Giao diện Web Dashboard & REST/WebSocket API

Truy cập **`http://127.0.0.1:8000`** để sử dụng Trung tâm Điều khiển:
1. **Thanh chuyển chế độ (`Mode Control Bar`)**:
   - **`Face Recognition (1)`**: Chạy Camera + FaceID + Liveness + `VoiceController` từ khóa.
   - **`Gesture Control (2)`**: Nhả Camera FaceID, bật MediaPipe Holistic nhận diện cử chỉ + giữ `VoiceController` từ khóa.
   - **`Gemini AI (3)`**: Tạm dừng Camera & `VoiceController` thường để `GeminiAIController` độc chiếm micro trò chuyện tự nhiên.
   - **`Dừng Hệ Thống (Shutdown)`**: Dừng toàn bộ luồng nền, camera, micro và thoát máy chủ an toàn.
2. **Khung Video trực tiếp (`/video_feed`) + Thanh Đổi Nguồn Camera + Canvas Overlay**:
   - Thanh chọn nguồn ngay phía trên khung video cho phép đổi nguồn camera trực tiếp mà **không cần tắt `main.py`** (áp dụng cho cả chế độ Face & Gesture):
     - **Tự động (Yanshee → Máy tính)**: ưu tiên Yanshee, tự chuyển sang webcam máy tính / USB rời nếu luồng Yanshee chưa bật.
     - **Camera Robot Yanshee**: chuyển sang luồng MJPEG của robot.
     - **Camera máy tính / Webcam rời (Index 0, 1, ...)**: chọn trực tiếp webcam tích hợp hoặc webcam USB gắn rời (bấm **Quét cam** nếu vừa cắm thêm webcam USB).
   - Hiển thị MJPEG stream từ Webcam/Robot (hoặc từ Gesture mode) kèm bounding box, tên người dùng, độ tin cậy và tiến trình Liveness.
3. **Bảng điều khiển Robot trực tiếp (`Điều khiển Robot`)**:
   - Các nút nhanh: Tiến (`Forward`), Lùi (`Backward`), Trái (`TurnLeft`), Phải (`TurnRight`), Chào (`RaiseRightHand`), Nhảy múa (`WakaWaka`), Ôm (`Hug`), Sút bóng (`Football_RKick`), Reset (`Reset`). *(Lưu ý: chỉ gửi được khi Robot đang `connected`, nếu Robot offline API trả HTTP 400).*
4. **Giọng nói, TTS Tiếng Việt & Dạy từ khóa (`Smart Memory`)**:
   - Nút bật/tắt mic (`VoiceController`), ô nhập text phát TTS tiếng Việt, và form thêm từ khóa mới cho động tác (lưu thẳng vào [`data/robot_memory.json`](data/robot_memory.json)).
5. **Giám sát tài nguyên & Nhật ký thời gian thực**:
   - Vòng tròn CPU, RAM, Disk, chỉ số Cam FPS, Latency, Uptime, Motion Progress, Action Queue và log sự kiện qua WebSocket (`/ws`).

**Tóm tắt Endpoint Backend (`dashboard/app.py`):**
- `GET /` — Trang HTML Dashboard
- `GET /video_feed` — Luồng video MJPEG
- `WS /ws` — Kênh WebSocket đẩy sự kiện realtime *(cần gói `websockets`)*
- `GET /api/status` — Trạng thái chế độ, camera, nguồn camera hiện tại, robot, voice, queue, memory
- `GET /api/cameras` — Liệt kê nguồn camera Yanshee và các webcam cục bộ đang khả dụng
- `POST /api/camera/source` — Đổi nguồn camera trực tiếp (`{"mode": "auto"|"yanshee"|"local", "camera_index": 0|1|null}`)
- `POST /api/mode` — Đổi chế độ (`{"mode": "face" | "gesture" | "ai"}`)
- `POST /api/shutdown` — Tắt toàn bộ hệ thống
- `POST /api/robot/motion` — Đưa cử động vào `ActionQueue` (`{"motion": "Forward"}`)
- `POST /api/tts` — Phát câu nói tiếng Việt (`{"text": "..."}`)
- `POST /api/voice/toggle` — Bật/tắt `VoiceController`
- `GET /api/memory` — Thống kê & danh sách toàn bộ 39 hành động
- `POST /api/memory/learn` — Dạy từ khóa mới (`{"motion": "...", "keyword": "..."}`)

**Điều khiển dự phòng qua Terminal CLI:**
Trên terminal đang chạy `main.py`, có thể gõ trực tiếp `1` / `face`, `2` / `gesture`, `3` / `ai` (hoặc `chat`, `gemini`), và `quit` / `exit` / `q`. Cả CLI và Dashboard đều gọi qua [`mode_coordinator.py`](mode_coordinator.py).

---

### 5. Điều khiển bằng Giọng nói Tiếng Việt & Cử chỉ

#### 🟢 Khi ở Chế độ Face (`1`) hoặc Gesture (`2`) — Lệnh từ khóa (`RobotMemory`):
Các từ khóa mặc định trong [`data/robot_memory.json`](data/robot_memory.json) (39 hành động, 171 từ khóa):
- **Chào / Vẫy tay / Ôm**: *"chào bạn"*, *"vẫy tay"*, *"giơ tay"* → `RaiseRightHand`; *"xin chào"*, *"ăn mừng"* → `Victory`; *"ôm"*, *"ôm đi"* → `Hug`.
- **Di chuyển**: *"tiến lên"*, *"đi thẳng"* → `Forward`; *"lùi lại"* → `Backward`; *"rẽ trái"* → `TurnLeft`; *"rẽ phải"* → `TurnRight`; *"dừng lại"*, *"đứng yên"* → `Stop`; *"đứng thẳng"*, *"reset"* → `Reset`.
- **Biểu diễn / Vận động**: *"nhảy đi"*, *"nhảy múa"*, *"quẩy lên"* → `WakaWaka`; *"hít đất"*, *"chống đẩy"* → `PushUp`; *"tập thể dục"* → `GetUp`; *"ngồi xuống"* → `EnterEnergySavingSquat`; *"đứng dậy"* → `ExitEnergySavingReset`.
- **Bóng đá & Chiến đấu**: *"sút trái"*, *"sút phải"*, *"bắt bóng"*, *"đấm bên trái"*, *"đấm thẳng tay phải"*...
- **Âm thanh / Nhạc**: *"phát nhạc"* → `PlayMusic`; *"tắt nhạc"* → `StopMusic`; *"tăng âm lượng"*, *"giảm âm lượng"*, *"tắt âm thanh"*, *"bật âm thanh"*.

#### 🧠 Khi ở Chế độ Gemini AI (`3`) — Trò chuyện & Hiểu ý định Tự nhiên:
Có thể nói câu tự nhiên bất kỳ, ví dụ:
- *"Giơ tay phải lên chào mọi người đi"* → AI phản hồi và phát sự kiện `RaiseRightHand`.
- *"Bạn nhảy một bài cho tôi xem nào"* → AI trả lời và kích hoạt `WakaWaka`.
- *"Hôm nay bạn thấy thế nào?"* → AI trò chuyện đóng vai Robot Yanshee.

#### 🖐️ Khi ở Chế độ Gesture (`2`) — Cử chỉ qua Camera:
- **Khóa / Mở điều khiển**: Giữ lòng bàn tay xòe 5 ngón (`Palm`) trong **5 giây** → trong vòng 5 giây tiếp theo đưa ngón cái xuống (**Dislike**) để **Khóa**, hoặc ngón cái lên (**Like**) để **Mở khóa** (chờ 3 giây khởi động lại).
- **Điều khiển động tác**: Giơ 1 tay phải (`RaiseRightHand`), giơ 2 tay (`Victory`), đấm thẳng / đấm ngang trái-phải, ôm 2 tay trước ngực (`Hug`), đá chân trái/phải (`Football_LKick`/`Football_RKick`), và bỏ tay xuống để `Stop` + `Reset`.

---

## 🛠️ PHẦN 6: CÔNG CỤ HỖ TRỢ & KIỂM THỬ

*(Trên Linux/macOS, thay `.\.venv\Scripts\python.exe` bằng `./.venv/bin/python`)*

| Lệnh chạy (từ thư mục gốc dự án) | Chức năng |
| :--- | :--- |
| `.\.venv\Scripts\python.exe -X utf8 tools/test_dashboard_integration.py` | Chạy bộ kiểm thử tích hợp tự động 9 kịch bản (ModeCoordinator, Camera/Voice lifecycle, Đa nguồn Camera & Auto-Fallback, REST API, TTS, Memory, Shutdown). |
| `.\.venv\Scripts\python.exe -X utf8 probe_cams.py` | Quét tất cả camera cục bộ (`0..4`), hiển thị index và độ phân giải tương ứng. |
| `.\.venv\Scripts\python.exe -X utf8 tools/check_db.py` | Kiểm tra nhanh tổng số users và embeddings hiện có trong SQLite DB. |
| `.\.venv\Scripts\python.exe -X utf8 tools/view_db.py` | Hiển thị chi tiết từng user và danh sách face embeddings trong SQLite DB. |
| `.\.venv\Scripts\python.exe -X utf8 tools/reset_embeddings.py` | Xóa toàn bộ embeddings trong DB (có xác nhận `YES`) khi thay đổi model nhận diện. |
| `.\.venv\Scripts\python.exe -X utf8 tools/check_camera.py` | Mở trực tiếp camera theo `CAMERA_INDEX` để kiểm tra hình ảnh (nhấn `q` để thoát; cần màn hình GUI). |
| `.\.venv\Scripts\python.exe -X utf8 tools/check_robot.py` | Kiểm tra ping tới `ROBOT_IP:ROBOT_PORT` và thử gửi lệnh motion `"wave"`. |
| `.\.venv\Scripts\python.exe -X utf8 tools/test_yanshee_camera.py --ip <IP> --show` | Kiểm tra kết nối, đo FPS/latency và xem thử luồng MJPEG `stream.mjpg` từ Robot. |
| `.\.venv\Scripts\python.exe -X utf8 tools/check_tts.py` | Kiểm tra Local TTS (`SpeechEngine`: Windows SAPI / `pyttsx3`) trên máy tính. |
| `.\.venv\Scripts\python.exe -X utf8 test_voice_mic.py` | Kiểm tra micro, độ nhạy `energy_threshold` và nhận diện 3 lượt câu lệnh tiếng Việt. |
| `.\.venv\Scripts\python.exe -X utf8 test_gemini_ai_controller.py` | Kiểm tra truy vấn 9Router / Gemini AI và khả năng trả về JSON action/chat. |
| `.\.venv\Scripts\python.exe -X utf8 run_ai.py` | Chạy nhanh chế độ Gemini AI độc lập (phím hoặc micro). |
| `.\.venv\Scripts\python.exe -X utf8 tools/fake_user_verified.py` | Script test phát sự kiện `USER_VERIFIED` giả lập *(lưu ý: script hiện chưa gọi `robot_action.start()`, dùng tham khảo sự kiện)*. |

---

## ❓ PHẦN 7: XỬ LÝ SỰ CỐ THƯỜNG GẶP (FAQ)

1. **Mở `http://127.0.0.1:8000` nhưng log không cập nhật, Face Recognition không chạy hoặc Console báo `No supported WebSocket library detected` / HTTP `404` cho `/ws`?**
   - Chạy bổ sung: `.\.venv\Scripts\python.exe -m pip install websockets` (hoặc `./.venv/bin/python -m pip install websockets`) rồi khởi động lại `main.py`.
2. **Mở `python main.py` nhưng chưa mở trình duyệt thì FaceID có chạy không?**
   - Không. `RecognitionPipeline` chỉ xử lý khung hình khi có trình duyệt mở **`http://127.0.0.1:8000`** và kết nối WebSocket `/ws`.
3. **Phát TTS tiếng Việt (hoặc chạy `run_ai.py`) bị trễ ~5 giây mới phát ra loa máy tính?**
   - Do `AUDIO_OUTPUT_MODE` mặc định là `"BOTH"` trong [`config.py`](config.py) nên `VietnameseTTS` cố kết nối SSH tới Robot (đang tắt) trước khi timed out. Hãy đặt `AUDIO_OUTPUT_MODE=PC` trong file `.env` (hoặc sửa trong [`config.py`](config.py)).
4. **Cài `requirements.txt` bị lỗi ở `mediapipe==0.10.14` hoặc `PyAudio`?**
   - Lỗi `mediapipe`: do bạn đang dùng Python 3.12+ / 3.13+ hoặc Python 32-bit. Hãy cài đúng **Python 3.10 hoặc 3.11 (64-bit)**.
   - Lỗi `PyAudio` trên Ubuntu/macOS: cài trước `portaudio19-dev python3-dev` (Ubuntu) hoặc `brew install portaudio` (macOS) rồi mới chạy `pip install -r requirements.txt`.
5. **Lỗi `UnicodeEncodeError` khi chạy `run_ai.py` hoặc script test trên Windows?**
   - Luôn chạy Python kèm cờ `-X utf8` (ví dụ: `.\.venv\Scripts\python.exe -X utf8 run_ai.py`) để hỗ trợ tiếng Việt UTF-8 và emoji trên terminal Windows.
6. **9Router không chạy hoặc chế độ Gemini AI chỉ trả lời bằng từ khóa / báo bận mạng?**
   - Xem hướng dẫn đầy đủ ở [`README_GEMINI_AI.md`](README_GEMINI_AI.md) để chọn dùng **Google Gemini API trực tiếp** (`GEMINI_API_KEY` trong `.env`) hoặc cài và chạy **9Router** (`npm install -g 9router` rồi gõ `9router`).
7. **Micro thu âm không nhạy hoặc bắt nhầm tiếng ồn?**
   - Chạy `.\.venv\Scripts\python.exe -X utf8 test_voice_mic.py` để xem ngưỡng `energy_threshold` thực tế (hệ thống tự giới hạn từ `150` đến `350` khi khởi động). Nên đứng cách micro 0.5m – 1m và nói rõ ràng. Nếu máy có nhiều micro, chỉnh `VOICE_MIC_INDEX` trong [`config.py`](config.py).
8. **Robot không phản hồi lệnh khi đã bật và kết nối Wi-Fi?**
   - Kiểm tra IP thực tế của Robot trùng với `ROBOT_IP` trong [`config.py`](config.py), chạy `ping <ROBOT_IP>` và `.\.venv\Scripts\python.exe tools/check_robot.py`.
9. **Không kết nối được Camera Robot Yanshee hoặc bị xung đột với App Yanshee trên điện thoại?**
   - Kiểm tra máy tính và robot có chung mạng Wi-Fi/LAN và `ROBOT_IP` trong [`config.py`](config.py) đã đúng chưa, sau đó chạy `.\.venv\Scripts\python.exe -X utf8 tools/test_yanshee_camera.py --ip <ROBOT_IP>` để chẩn đoán.
   - Camera `/dev/video0` của Raspberry Pi chỉ cho phép 1 luồng truy cập: hãy thoát màn hình xem camera trên App Yanshee trước khi chạy `ssh -t pi@<ROBOT_IP> "python3 /home/pi/yanshee_mjpeg_streamer.py"`. Khi dừng dùng với máy tính, nhấn `Ctrl + C` ở cửa sổ SSH để trả camera lại cho App (nếu rớt mạng làm tiến trình cũ còn kẹt cổng `8000`, chạy `ssh -t pi@<ROBOT_IP> "pkill -f yanshee_mjpeg_streamer.py"`).
10. **Không biết webcam laptop hay webcam USB rời ở index nào?**
   - Chạy `.\.venv\Scripts\python.exe -X utf8 probe_cams.py` hoặc bấm nút **Quét cam** ngay trên thanh điều khiển camera của Web Dashboard để xem danh sách index (`0`, `1`, `2`, ...) và độ phân giải tương ứng.
11. **Thư mục `sim_yanshee (1)/` hoặc file `YanAPI.py` chạy bị báo thiếu `backend` / `openadk`?**
   - `YanAPI.py` là wrapper SDK cũ không còn được `main.py` sử dụng (hệ thống hiện dùng HTTP client [`robot/yanshee_client.py`](robot/yanshee_client.py)).
   - Thư mục `sim_yanshee (1)/` hiện chỉ chứa giao diện HTML 3D và tài liệu/script tham khảo (thiếu thư mục `backend/` nên `sim_yanshee (1)/run.py` và `start.bat` không thể chạy độc lập nếu chưa bổ sung `backend/`).
