# 📄 Tài Liệu Kỹ Thuật Toàn Diện: Hệ Thống Điều Khiển Yanshee (Voice + Cam + Main)
> **Vai trò:** Kiến trúc sư Phần mềm (Software Architect)  
> **Phạm vi phân tích:** Toàn bộ hệ thống (`main_control.py`, `voice_control.py`, `cam_control.py`)

---

## 1. CẤU TRÚC CỦA CODE (CODE STRUCTURE)

### 1.1 Thư Viện Được Import

| Thư viện | Tệp sử dụng | Loại | Vai trò |
|---|---|---|---|
| `threading`, `queue` | `main`, `cam` | Built-in | Xử lý đa luồng (chạy song song Voice/Cam/Main) và hàng đợi (PriorityQueue). |
| `os`, `sys`, `time`, `re` | `main`, `voice`, `cam` | Built-in | Tiện ích hệ thống, delay, xử lý Regex (lọc NLP). |
| `struct`, `itertools` | `voice`, `cam` | Built-in | Giải mã PCM âm thanh (đo độ ồn), tạo bộ đếm queue tuần tự. |
| `socket` | `main` | Built-in | Kiểm tra ping TCP (Health check robot). |
| `speech_recognition` | `voice` | Bên 3 | Thu âm từ micro và gọi Google Speech API. |
| `rapidfuzz` | `voice` | Bên 3 | So khớp mờ lệnh giọng nói (Fuzzy Matching). |
| `cv2` (OpenCV) | `cam` | Bên 3 | Đọc webcam, vẽ HUD, hiển thị khung hình. |
| `mediapipe` | `cam` | Bên 3 | Nhận diện AI khung xương (Pose) và bàn tay (Hands). |
| `PIL` (Pillow) | `cam` | Bên 3 | Vẽ font chữ tiếng Việt UTF-8 lên khung hình OpenCV. |
| `YanAPI` | `main` | SDK | Bộ SDK giao tiếp HTTP với Robot Yanshee. |

---

### 1.2 Các Hằng Số & Biến Toàn Cục Quan Trọng

**Trong `main_control.py` (Trung tâm):**
- `ROBOT_IPS`: Danh sách IP robot (vd: `["127.0.0.1"]`).
- `robots`, `robots_lock`: Mảng lưu các kết nối Robot đang sống và khóa chống tranh chấp luồng (Mutex).
- `command_queue`: Hàng đợi ưu tiên (`PriorityQueue`).

**Trong `voice_control.py` (Giọng nói):**
- `MOTION_MAP`, `STOPWORDS`, `NUMBER_WORDS`: Bộ từ điển lõi định nghĩa ngôn ngữ giao tiếp.
- `_EXACT_LIST`, `_FUZZY_PHRASES`: Cache được build 1 lần khi import giúp tìm kiếm siêu tốc.

**Trong `cam_control.py` (Camera):**
- Trạng thái hệ thống: `is_system_locked` (Cờ khóa an toàn), `palm_counter` (Đếm thời gian xòe tay).
- Cấu hình Pose: `STABILITY_FRAMES` (Số frame cần giữ yên - mặc định 8), `COOLDOWN_SEC` (Thời gian hồi chiêu chống spam - 3s).

---

### 1.3 Các Hàm Chính Theo Từng File

#### 🧠 `main_control.py`
- `connect_all_robots()`: Luồng ngầm 1. Chạy lặp mỗi 10s để tự động kết nối TCP tới các IP.
- `health_check_robots()`: Luồng ngầm 2. Chạy lặp mỗi 5s để đá văng các IP rớt mạng, tránh crash.
- `_execute_on_single_robot(ip, action, data)`: Hàm gọi `YanAPI` điều khiển robot. Trực tiếp xử lý cờ khóa độc quyền `voice_is_busy`.
- `main_loop()`: Vòng lặp Controller. Lấy lệnh từ queue, chạy 2 sensor và phân phối lệnh.

#### 🎤 `voice_control.py`
- `_compute_rms_from_audio()`: Lọc tiếng ồn (Noise Gate).
- `normalize_text()`: Làm sạch văn bản, chuyển số chữ $\rightarrow$ số.
- `collect_commands()`: NLP Engine cốt lõi. Tách đa lệnh (ví dụ có từ "rồi", "và") và so khớp từ khóa.
- `start_voice_control()`: Vòng lặp thu âm $\rightarrow$ Noise Gate $\rightarrow$ Google API $\rightarrow$ Đẩy vào Queue.

#### 📷 `cam_control.py`
- `detect_relaxed_thumb()`, `detect_open_palm()`: Logic nhận diện Like/Dislike và Xòe tay.
- `send_command()`: Chặn gửi lệnh nếu hệ thống bị Khóa hoặc đang dính Cooldown.
- `_send_to_robot()`: Map hành động $\rightarrow$ Đẩy lệnh vào Queue. **Check cờ `voice_is_busy` để drop nếu Voice đang chạy**.
- `start_cam_control()`: Vòng lặp xử lý 25fps khung hình $\rightarrow$ Tracker $\rightarrow$ Vẽ UI.

---

## 2. CÁCH CODE HOẠT ĐỘNG (HOW IT WORKS - WORKFLOW)

### 2.1 Luồng Xử Lý Tổng Thể Hệ Thống (End-to-End Pipeline)

```mermaid
flowchart TD
    A([🚀 Khởi động Hệ Thống]) --> B[Bật Luồng Connect & Health Check Robot]
    B --> C[Bật Luồng Voice Control]
    B --> D[Bật Luồng Camera Control]
    
    C -->|Priority 1| Q[(Priority Queue)]
    D -->|Priority 2| Q
    
    Q --> E[Main Loop rút lệnh: get()]
    E --> F{Ai ra lệnh?}
    
    F -- Voice --> G[Bật voice_is_busy = True\nChặn Cam]
    G --> H[Gọi Robot thực thi đồng bộ]
    H --> I[Chờ Robot diễn xong (Idle)\nTắt voice_is_busy = False]
    
    F -- Cam --> J[Gọi Robot thực thi bất đồng bộ]
```

### 2.2 Chi Tiết Computer Vision Engine (`cam_control.py`)

```mermaid
flowchart TD
    A([Khung hình Webcam]) --> B[MediaPipe Holistic Process]
    B --> C{Nhận diện Tay}
    
    C -- Xòe 5s + Dislike --> D[Khóa Hệ thống\n(is_system_locked = True)]
    C -- Xòe 5s + Like --> E[Mở khóa\n(Booting 3s)]
    
    B --> F{Nhận diện Xương khớp}
    F --> G[Đo Tỷ Lệ Cơ Thể Động\nChiều cao thân, Rộng vai]
    G --> H{Cử chỉ khớp đk?}
    H -- Sút bóng / Đấm / Chào --> I{Giữ yên 8 frames?}
    I -- Có --> J{Đang bị Khóa/Cooldown/Voice chạy?}
    J -- Không --> K[Đẩy lệnh vào Queue]
    J -- Có --> L[Hủy lệnh]
```

---

### 2.3 Input / Output & Cấu Trúc Lệnh (Command Object)

| | Mô tả |
|---|---|
| **Input** | Giọng nói (Microphone) + Hình ảnh (Webcam 25fps). |
| **Trung gian 1** | Tọa độ điểm xương 3D (Cam) + Text tiếng Việt từ API (Voice). |
| **Trung gian 2** | PriorityQueue nhận tuple lệnh. |
| **Output cuối** | Tín hiệu HTTP POST tới Robot (YanAPI). |

**Cấu trúc lệnh trong Priority Queue:**
```python
(
    priority,   # 1 = Voice, 2 = Cam
    seq_id,     # Đảm bảo thứ tự FIFO khi priority bằng nhau
    source,     # "voice" hoặc "cam"
    action,     # "sync_play_motion", "stop_motion", "exit", ...
    data        # {"name": "Forward", "repeat": 2}
)
```

---

### 2.4 Giải Phẫu Chi Tiết Cách Code Hoạt Động (Deep-Dive Logic)

#### ① Cơ Chế Quản Lý Đa Luồng & Giải Quyết Xung Đột (`main_control.py`)
Code sử dụng thư viện `threading` để khởi tạo 4 luồng song song:
1. `_t_connect`: Chạy ngầm `connect_all_robots()`. Dùng socket quét cổng 9090. Nếu ping thành công $\rightarrow$ nạp đối tượng `YanAPI` vào mảng `robots`.
2. `_t_health`: Chạy ngầm `health_check_robots()`. Ping liên tục mỗi 5s, nếu timeout $\rightarrow$ xóa IP khỏi mảng `robots`, chống ứng dụng bị treo (crash).
3. `t_voice`: Luồng nhận diện âm thanh.
4. `t_cam`: Luồng nhận diện hình ảnh.

**Logic Xung Đột (Race Condition):**
Tất cả các luồng đổ lệnh vào chung một hàng đợi `command_queue = queue.PriorityQueue()`. 
Mỗi lệnh có dạng: `(Priority, Sequence, Source, Action, Data)`.
Do `voice_control` luôn đặt `Priority = 1`, còn `cam_control` là `Priority = 2`, lệnh Giọng nói luôn được rút ra (Pop) xử lý trước nếu có 2 lệnh đến cùng lúc.

Khi lệnh Giọng nói yêu cầu Robot chạy (vd: `sync_play_motion`), Main thread sẽ bật biến `command_queue.voice_is_busy = True`. Code bên trong `cam_control.py` (dòng 70) liên tục kiểm tra biến này qua `getattr()`. Nếu thấy `True`, hàm `_send_to_robot()` của Camera sẽ lập tức dùng lệnh `return` để HỦY BỎ mọi cử chỉ đang nhận diện, nhường toàn bộ quyền điều khiển cho Giọng nói.

#### ② Logic Thuật Toán Xử Lý Ngôn Ngữ Tự Nhiên (`voice_control.py`)
Luồng đi của dữ liệu âm thanh qua 4 bước:

- **Bước 1 (Lọc Nhiễu Bằng RMS):** Dữ liệu sóng âm thô (`PCM 16-bit`) được đọc qua hàm `audio.get_raw_data()`. Code dùng `struct.unpack('<h')` để giải mã byte thành số nguyên. Từ đó tính ra **Root Mean Square (RMS)**. Nếu `RMS < 0.008` (Môi trường im lặng hoặc tiếng quạt), vòng lặp `continue` bỏ qua, không gửi lên Google API để tránh tốn băng thông.
- **Bước 2 (Chuyển đổi Text):** `recognize_google` chuyển âm thanh thành chuỗi chữ tiếng Việt (vd: `"hãy tiến lên 2 bước rồi dừng lại nhé"`).
- **Bước 3 (Làm Sạch - Normalize):** Dùng biểu thức chính quy Regex `_STOPWORD_PATTERN.sub()` để cắt bỏ từ thừa (stopwords) như "hãy", "nhé", biến chuỗi thành `"tiến lên 2 bước rồi dừng lại"`. Tiếp theo, Regex đổi chữ "hai" thành số "2".
- **Bước 4 (Tách Đa Lệnh & So Khớp):** 
  - Code dùng `re.split(r'\s+(?:rồi|và)\s+', text)` để băm chuỗi thành mảng các hành động con: `["tiến lên 2 bước", "dừng lại"]`.
  - Vòng lặp duyệt qua mảng này. Đầu tiên chạy **Exact Match** (ưu tiên cụm từ dài nhất trước để tránh nhầm chữ "sút" với "sút mạnh"). Nếu không khớp, chạy qua **Fuzzy Match** (thư viện `rapidfuzz`), sử dụng 2 bộ tính điểm `token_set_ratio` và `WRatio` chạy song song. Ngưỡng chấp nhận (Threshold) tự động điều chỉnh từ 55% $\rightarrow$ 65% tùy theo độ dài chuỗi để đảm bảo tìm ra lệnh chính xác nhất.

#### ③ Thuật Toán Thị Giác Máy Tính - Computer Vision (`cam_control.py`)
Code lấy 25 khung hình mỗi giây từ OpenCV (`cv2.VideoCapture`), đổi hệ màu BGR sang RGB rồi đưa qua mô hình mạng nơ-ron MediaPipe Holistic để trả về danh sách 33 điểm xương tọa độ 3D.

- **Logic Đo Tỷ Lệ Cơ Thể Động:** Thay vì check xem tay có cao hơn pixel số 200 không (rất dễ sai nếu người đứng xa camera), code tính `shoulder_width` (Khoảng cách X giữa 2 vai) và `torso_height` (Khoảng cách Y từ vai xuống hông). Từ đó, điều kiện nhận diện được scale chuẩn xác: ví dụ tay phải đấm thẳng khi `Khoảng cách (Cổ tay - Vai) < shoulder_width * 0.5`.
- **Logic Chống Nhiễu Khung Hình (Stabilizer):** Khi bạn vung tay, xương sẽ bay qua rất nhiều vùng điều kiện khác nhau. Code dùng biến `pose_gesture_counter`. Mỗi khi một tư thế khớp (vd: Đấm thẳng), bộ đếm tăng 1. Phải thỏa mãn **liên tiếp 8 khung hình** (`STABILITY_FRAMES = 8`) và tay không xê dịch quá `SPATIAL_THRESHOLD = 0.03`, code mới xác nhận lệnh đó là thật.
- **Logic Xác Thực An Toàn 2 Lớp:** 
  - Hệ thống tính khoảng cách giữa các lóng tay (`lm[8].y > lm[6].y`) để biết tay đang Mở hay Gập.
  - Phải giơ bàn tay mở (Palm) và tích lũy bộ đếm `palm_counter` liên tục đạt $5 \times 25 = 125$ frames. 
  - Sau đó, hệ thống bắt đầu đếm ngược thời gian `palm_pause_timestamp`. Trong lúc đếm ngược, code theo dõi khoảng cách giữa Ngón cái (`lm[4]`) và các ngón gập (`lm[8, 12, 16]`). Nếu ngón cái chỉa lên $\rightarrow$ Like (Mở khóa `is_system_locked = False`). Nếu ngón cái chỉa xuống $\rightarrow$ Dislike (Khóa).

---

## 3. HƯỚNG DẪN SỬ DỤNG (HOW TO USE)

### 3.1 Yêu Cầu Môi Trường

| Yêu cầu | Phiên bản khuyến nghị |
|---|---|
| Python | 3.8 - 3.10 |
| Phần cứng | Camera (Webcam) + Microphone (Cục bộ/USB) |
| Mạng | Kết nối Internet (Cho API Giọng nói) + Chung Wi-Fi với Yanshee |

### 3.2 Cài Đặt Thư Viện (Pip Install)

Bạn chỉ cần chạy các câu lệnh sau để cài đặt toàn bộ hệ thống:

```bash
# Cài đặt thư viện Hình ảnh & Core
pip install opencv-python mediapipe numpy pillow requests urllib3 connexion python-dateutil six attrs

# Cài đặt thư viện Giọng nói
pip install SpeechRecognition pyaudio rapidfuzz

# LƯU Ý WINDOWS: Nếu cài pyaudio bị lỗi C++, hãy dùng pipwin:
pip install pipwin
pipwin install pyaudio
```

### 3.3 Ví Dụ Thực Tế (Chạy Hệ Thống)

Chỉ cần khởi chạy 1 file duy nhất. Mọi luồng Camera và Giọng nói sẽ tự động kích hoạt:

```bash
# Sửa IP trong main_control.py (nếu cần) và chạy:
python main_control.py
```

**Màn hình Console sẽ hiện:**
```
============================================================
   HỆ THỐNG ĐIỀU KHIỂN YANSHEE (VOICE + CAMERA AI)
   IP Robot cấu hình: ['127.0.0.1']
============================================================
[Main Control] *** Kết nối thành công: 127.0.0.1 ***
[READY] Đang chờ lệnh điều khiển...

🎤 Đang nghe lệnh... (Nói đi)
[09:20:01] Nhận lệnh Cam: punch_forward_right
[MAIN THREAD] Nhận lệnh từ CAM -> 'sync_play_motion'
  > [127.0.0.1] Động tác: RightHitForward (repeat=1) [CAM]
```

### 3.4 Bảng Danh Sách Lệnh Hợp Nhất (Voice + Camera)

| Lệnh Nói / Voice Command | Cử Chỉ Cơ Thể / Pose Camera | Motion Robot Tương Ứng |
|---|---|---|
| *"tiến lên", "đi lùi", "rẽ trái", "bước tới 3 bước"* | Không áp dụng (An toàn) | `Forward`, `Backward`, `TurnLeft`, `OneStepForward`... |
| *"dừng lại", "đứng yên"* | Buông thõng thẳng 2 tay dọc cơ thể | `Stop` + `Reset` |
| *"tạm biệt", "giơ tay"* | Giơ 1 cánh tay cao hơn vai | `RaiseRightHand` |
| *"xin chào", "hello"* | Giơ 2 tay lên cao hình chữ V | `Victory` |
| *"đấm thẳng", "tấn công"* | Tay vươn thẳng tới trước Camera | `LeftHitForward` / `RightHitForward` |
| *"đấm ngang"* | Đưa tay ngang tầm vai ra hai bên | `LeftSidePunch` / `RightSidePunch` |
| *"sút bóng"* | Nấc chân trái/phải lên cao hơn gối | `Football_LKick` / `Football_RKick` |
| *"ôm đi"* | Vắt chéo hai tay ôm trước ngực | `Hug` |
| *"tắt chương trình"* | Xòe tay 5s $\rightarrow$ Đưa dấu Dislike | `exit` (Thoát hoàn toàn hệ thống) |
| *"tăng âm lượng 20%", "phát nhạc"*| Không áp dụng | `volume_up_by`, `play_music` |

---

> [!TIP]
> Hệ thống được thiết kế với tính năng **Kháng nhiễu từ vựng (Fuzzy Matching)** bằng `rapidfuzz`. Dù bạn nói *"tiến lên"* hay nói lẹo lưỡi *"tiến lêm"*, hệ thống vẫn sẽ khớp lệnh `Forward` thành công với độ chính xác trên 60%. Lệnh Camera cũng được trang bị bộ đếm **Ổn định (Stabilizer)** 8 frame để chống nhận nhầm khi bạn đang vung tay.
