# 📄 Tài Liệu Kỹ Thuật: `voice_control.py`
> **Vai trò:** Kiến trúc sư Phần mềm (Software Architect)  
> **Phiên bản phân tích:** v2 (Optimized)  
> **File nguồn:** [voice_control.py](file:///c:/System/voice_control.py)

---

## 1. CẤU TRÚC CỦA CODE (CODE STRUCTURE)

### 1.1 Thư Viện Được Import

| Thư viện | Loại | Vai trò |
|---|---|---|
| `os`, `sys` | Built-in | Cấu hình encoding UTF-8 cho console Windows |
| `re` | Built-in | Xử lý regex: xóa stopwords, tách số chữ, tách chuỗi lệnh |
| `time` | Built-in | Delay khi gặp lỗi API (retry back-off) |
| `itertools` | Built-in | Tạo bộ đếm `_qc` cho priority queue (tránh tie-break) |
| `unicodedata` | Built-in | Chuẩn hóa Unicode, bỏ dấu tiếng Việt |
| `struct` | Built-in | Giải mã PCM 16-bit để tính RMS (không dùng numpy) |
| `speech_recognition` (`sr`) | Bên thứ 3 | Thu âm từ micro và gọi Google Speech API |
| `rapidfuzz` | Bên thứ 3 (tùy chọn) | Fuzzy Matching: so khớp mờ lệnh giọng nói |

> `rapidfuzz` được import trong khối `try/except` — nếu chưa cài, hệ thống vẫn chạy được bằng chế độ Keyword Match fallback.

---

### 1.2 Các Hằng Số & Biến Toàn Cục Quan Trọng

| Tên | Kiểu | Vai trò |
|---|---|---|
| `STOPWORDS` | `list[str]` | Danh sách từ thừa cần loại bỏ (vd: "robot ơi", "hãy", "xin") |
| `_STOPWORD_PATTERN` | `re.Pattern` | Regex pre-compiled cho stopwords (word-boundary safe) |
| `NUMBER_WORDS` | `dict` | Ánh xạ số chữ → số (vd: "hai mươi" → "20") |
| `_NUMBER_PATTERN` | `re.Pattern` | Regex pre-compiled cho số chữ (sorted dài→ngắn) |
| `MOTION_MAP` | `dict[str, set]` | Từ điển chính: `tên_motion` → `{tập_từ_khóa_tiếng_Việt}` |
| `_EXACT_LIST` | `list[tuple]` | Cache pre-built: danh sách `(phrase_gốc, phrase_không_dấu, motion_name)`, sorted theo độ dài giảm dần |
| `_FUZZY_PHRASES` | `list[str]` | Cache: danh sách phrase không dấu dùng cho Fuzzy Match |
| `_PHRASE_TO_MOTION` | `dict` | Cache: ánh xạ ngược `phrase_không_dấu` → `motion_name` |
| `_qc` | `itertools.count` | Bộ đếm tăng dần, đảm bảo thứ tự FIFO trong priority queue |
| `HAS_RAPIDFUZZ` | `bool` | Cờ kiểm tra xem `rapidfuzz` đã được cài chưa |

---

### 1.3 Các Hàm Chính

```
voice_control.py
│
├── strip_accents(text)            # Bỏ dấu tiếng Việt (NFD normalization)
├── _build_phrase_cache()          # Xây dựng 3 cấu trúc cache khi import
├── normalize_text(text, strip)    # Làm sạch chuỗi: xóa stopword, số chữ → số
├── _compute_rms_from_audio(audio) # Tính năng lượng âm thanh (RMS Noise Gate)
├── collect_commands(text)         # NLP Engine: tách + khớp lệnh từ chuỗi văn bản
│   └── _add(priority, action, data)   # Hàm nội bộ: tạo lệnh và push vào danh sách
│   └── do_action(motion, chunk, rep)  # Hàm nội bộ: ánh xạ motion → hành động hệ thống
└── start_voice_control(cmd_queue) # Vòng lặp chính: thu âm → nhận dạng → gửi lệnh
```

#### Chi tiết từng hàm:

**`strip_accents(text)`** — [Xem dòng 256](file:///c:/System/voice_control.py#L256-L259)  
Dùng `unicodedata.normalize("NFD")` để tách dấu khỏi ký tự gốc, sau đó lọc bỏ các ký tự dấu (category `Mn`). Giúp so khớp "tiến" == "tien" để tăng độ bền khi API nhận dạng sai dấu.

**`_build_phrase_cache()`** — [Xem dòng 235](file:///c:/System/voice_control.py#L235-L253)  
Chạy **1 lần duy nhất khi import module**. Duyệt toàn bộ `MOTION_MAP`, tạo ra 3 cấu trúc dữ liệu tối ưu: `_EXACT_LIST` (sorted dài → ngắn), `_FUZZY_PHRASES`, và `_PHRASE_TO_MOTION`. Tránh rebuild mỗi khi có lệnh mới vào.

**`normalize_text(text, strip=False)`** — [Xem dòng 266](file:///c:/System/voice_control.py#L266-L284)  
Pipeline làm sạch văn bản: lowercase → xóa dấu câu → xóa stopwords → đổi số chữ thành số → collapse khoảng trắng. Nếu `strip=True`, bỏ thêm dấu tiếng Việt cho fuzzy match.

**`_compute_rms_from_audio(audio)`** — [Xem dòng 287](file:///c:/System/voice_control.py#L287-L302)  
Tính giá trị **Root Mean Square (RMS)** từ dữ liệu PCM 16-bit raw bằng `struct.unpack`. Không dùng numpy để giảm dependency. Kết quả normalize về `[0, 1]`. Dùng làm **Noise Gate** — nếu RMS < 0.008 thì bỏ qua, không gọi API.

**`collect_commands(text)`** — [Xem dòng 305](file:///c:/System/voice_control.py#L305-L502)  
NLP Engine cốt lõi. Nhận chuỗi văn bản đã nhận dạng, phân tích và trả về danh sách lệnh có cấu trúc.

**`start_voice_control(cmd_queue)`** — [Xem dòng 507](file:///c:/System/voice_control.py#L507-L641)  
Vòng lặp vô hạn chính: thu âm → noise gate → Google API → NLP → đẩy lệnh vào `cmd_queue`.

---

## 2. CÁCH CODE HOẠT ĐỘNG (HOW IT WORKS - WORKFLOW)

### 2.1 Luồng Xử Lý Tổng Thể (End-to-End Pipeline)

```mermaid
flowchart TD
    A([🚀 Khởi động: start_voice_control]) --> B[Cấu hình Recognizer\nAcoustic Tuning cho tiếng Việt]
    B --> C[Đo tạp âm môi trường\nadjust_for_ambient_noise 2s]
    C --> D{🔁 Vòng lặp vô hạn}

    D --> E[Thu âm từ Microphone\ntimeout=8s, limit=10s]
    E --> F{RMS < 0.008?}

    F -- Có: Tiếng ồn nhỏ --> D
    F -- Không: Giọng nói rõ --> G[Gọi Google Speech API\nlanguage=vi-VN]

    G --> H{Nhận dạng OK?}
    H -- UnknownValueError --> D
    H -- RequestError --> I[Tăng consecutive_errors\nSleep & Re-calibrate]
    I --> D

    H -- Thành công --> J[collect_commands - NLP Engine]
    J --> K[Push lệnh vào cmd_queue]
    K --> D
```

---

### 2.2 Chi Tiết NLP Engine: `collect_commands(text)`

```mermaid
flowchart TD
    A([Input: chuỗi văn bản]) --> B{Có lệnh tắt chương trình?}
    B -- Có --> Z1([Trả về lệnh 'exit'])

    B -- Không --> C{Có lệnh dừng nhạc?}
    C -- Có --> D[Thêm lệnh 'stop_music'\nCắt phần nhạc khỏi text]
    D --> E{Còn text không?}
    E -- Không --> Z2([Trả về danh sách lệnh])
    E -- Có --> F

    C -- Không --> F{Có lệnh âm lượng X% cụ thể?}
    F -- Có --> Z3([Trả về volume_up_by / volume_down_by / set_volume])

    F -- Không --> G{Có từ 'dừng/thôi/ngừng'?}
    G -- Có --> Z4([Trả về stop_motion + Reset])

    G -- Không --> H[normalize_text - Làm sạch văn bản]
    H --> I[Tách đa lệnh bằng từ nối\n'rồi', 'và', 'sau đó', 'tiếp tục']

    I --> J{Duyệt từng chunk}
    J --> K[Phân tích số lần lặp\nvd: '3 lần', '2 bước']
    K --> L[normalize_text với strip=True\ncho chunk]

    L --> M{Exact Match - Longest First}
    M -- Khớp --> N[do_action → Push lệnh]
    M -- Không khớp --> O{HAS_RAPIDFUZZ?}

    O -- Có --> P[Fuzzy Match:\ntoken_set_ratio + WRatio\nAdaptive threshold 55-65%]
    P --> N
    O -- Không --> Q[Keyword Match Fallback\nExact list longest-first]
    Q --> N
    N --> J
```

---

### 2.3 Input / Output

| | Mô tả |
|---|---|
| **Input** | Giọng nói người dùng thu qua microphone (tiếng Việt) |
| **Trung gian 1** | Dữ liệu âm thanh PCM 16-bit (`sr.AudioData`) |
| **Trung gian 2** | Chuỗi văn bản tiếng Việt từ Google Speech API (vd: `"tiến lên 3 bước rồi dừng lại"`) |
| **Trung gian 3** | Danh sách dict lệnh sau NLP (vd: `[{"priority":1, "action":"sync_play_motion", "data":{"name":"OneStepForward","repeat":3}}, ...]`) |
| **Output cuối** | Tuple được đẩy vào `cmd_queue`: `(priority, seq_id, source, action, data)` |

---

### 2.4 Xử Lý Rẽ Nhánh & Vòng Lặp Quan Trọng

#### ① Noise Gate (RMS Filter)
```
rms = _compute_rms_from_audio(audio)
if rms < 0.008:
    continue   ← Bỏ qua, không gọi API → tiết kiệm bandwidth
```

#### ② Tách Đa Lệnh (Multi-Command Split)
Chuỗi `"tiến lên 2 bước rồi ôm"` được tách thành 2 chunk:
- `"tiến lên 2 bước"` → `OneStepForward` × 2
- `"ôm"` → `Hug` × 1

Từ nối được nhận diện: **`rồi`**, **`và`**, **`sau đó`**, **`tiếp tục`**

#### ③ Adaptive Fuzzy Threshold
```
chunk_len <= 5  → threshold = 55%   (ngắn: "ôm", "lùi")
chunk_len <= 15 → threshold = 60%
chunk_len > 15  → threshold = 65%   (dài hơn → cần chắc hơn)
```

#### ④ Scorer Combo (Fuzzy)
Chạy song song 2 scorer, lấy kết quả có score cao nhất:
- `token_set_ratio`: Tốt khi từ bị đảo thứ tự ("quay trái" vs "trái quay")
- `WRatio`: Weighted ratio tổng hợp, ổn định hơn với chuỗi ngắn

#### ⑤ Re-Calibrate Định Kỳ
- **Mỗi 100 vòng lặp**: Tự động đo lại tạp âm nền
- **Khi lỗi API ≥ 5 lần liên tiếp**: Re-calibrate + sleep 3s (tránh spam API)

---

### 2.5 Cấu Trúc Lệnh (Command Object)

```python
# Mỗi lệnh được đẩy vào queue là một tuple:
(
    priority,   # int: 0 = khẩn cấp (exit), 1 = thông thường
    seq_id,     # int: số thứ tự tăng dần (đảm bảo FIFO)
    "voice",    # str: nguồn lệnh
    action,     # str: tên hành động (vd: "sync_play_motion", "exit", "volume_up")
    data        # dict: tham số bổ sung (vd: {"name": "Forward", "repeat": 2})
)
```

---

## 3. HƯỚNG DẪN SỬ DỤNG (HOW TO USE)

### 3.1 Yêu Cầu Môi Trường

| Yêu cầu | Phiên bản khuyến nghị |
|---|---|
| Python | 3.8+ |
| Hệ điều hành | Windows 10/11 (đã tối ưu), Linux/macOS |
| Microphone | Bất kỳ mic USB/built-in nào |
| Kết nối Internet | **Bắt buộc** (cho Google Speech API) |

---

### 3.2 Cài Đặt Thư Viện

```bash
# Thư viện bắt buộc
pip install SpeechRecognition

# Thư viện hỗ trợ microphone (bắt buộc cho sr.Microphone)
pip install pyaudio

# Nếu pip install pyaudio bị lỗi trên Windows, dùng lệnh sau:
pip install pipwin
pipwin install pyaudio

# Thư viện tùy chọn (khuyến nghị mạnh — tăng độ chính xác nhận dạng lệnh)
pip install rapidfuzz

# Cài đặt toàn bộ 1 lần
pip install SpeechRecognition pyaudio rapidfuzz
```

> [!WARNING]
> **PyAudio trên Windows** thường lỗi khi cài qua `pip` thông thường vì cần Visual C++ Build Tools. Dùng `pipwin install pyaudio` hoặc tải file `.whl` từ [Unofficial Python Binaries](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio).

> [!IMPORTANT]
> Module này **yêu cầu Internet** để gọi Google Speech Recognition API miễn phí (`recognize_google`). Không có Internet, lệnh nhận dạng giọng nói sẽ thất bại với `RequestError`.

---

### 3.3 Ví Dụ Thực Tế (Practical Examples)

#### Ví dụ 1: Chạy độc lập (Test thủ công)

```python
# Chạy trực tiếp file để test mic và nhận dạng lệnh
# Terminal: python voice_control.py

if __name__ == "__main__":
    start_voice_control()   # Không có queue → chỉ in kết quả ra console
```

**Kết quả mẫu khi nói "tiến lên 3 bước rồi dừng lại":**
```
🎤 Đang nghe lệnh... (Nói đi)
⏳ Đang xử lý giọng nói... (RMS=0.0412)
[VoiceCtrl] Transcribed: "tiến lên 3 bước rồi dừng lại"

[NLP] Phân tích lệnh: 'tiến lên 3 bước rồi dừng lại'
   [Exact Match] Khớp 'tiến lên' -> Lệnh: [Forward]
   [Exact Match] Khớp 'dừng lại' -> Lệnh: [Stop]
✅ Đã gửi 3 lệnh vào hệ thống.
```

---

#### Ví dụ 2: Tích hợp với `main_control.py` (Production)

```python
import queue
import threading
from voice_control import start_voice_control

# Tạo priority queue để nhận lệnh từ voice control
command_queue = queue.PriorityQueue()

# Chạy voice control trên một thread riêng (non-blocking)
voice_thread = threading.Thread(
    target=start_voice_control,
    args=(command_queue,),
    daemon=True,   # Tự tắt khi main thread kết thúc
    name="VoiceControlThread"
)
voice_thread.start()

# Main loop xử lý lệnh từ queue
print("Hệ thống đang chạy. Hãy nói lệnh vào microphone...")
while True:
    try:
        priority, seq_id, source, action, data = command_queue.get(timeout=1)
        print(f"[Main] Nhận lệnh: action='{action}', data={data}")

        # Xử lý lệnh theo action
        if action == "exit":
            print("Đang tắt hệ thống...")
            break
        elif action == "sync_play_motion":
            print(f"  → Robot thực hiện motion: {data['name']} x{data['repeat']}")
        elif action == "stop_motion":
            print("  → Robot dừng ngay lập tức")
        elif action == "play_music":
            print(f"  → Phát nhạc: {data['track']}")
        elif action == "volume_up_by":
            print(f"  → Tăng âm lượng {data['pct']}%")
        elif action == "set_volume":
            print(f"  → Đặt âm lượng về {data['vol']}%")
        # ... thêm các action khác

    except queue.Empty:
        continue   # Không có lệnh mới → tiếp tục chờ
```

---

#### Ví dụ 3: Test hàm `collect_commands` trực tiếp (Không cần mic)

```python
from voice_control import collect_commands

# Test chuỗi lệnh đơn
cmds = collect_commands("tiến lên")
# Kết quả: [{"priority":1, "source":"voice", "action":"sync_play_motion", "data":{"name":"Forward","repeat":1}}]

# Test đa lệnh với số lần lặp
cmds = collect_commands("đi nhanh 2 bước rồi dừng lại")
for cmd in cmds:
    print(f"Action: {cmd['action']}, Data: {cmd['data']}")
# Action: sync_play_motion, Data: {'name': 'Move_fast', 'repeat': 2}
# Action: stop_motion,      Data: {}
# Action: sync_play_motion, Data: {'name': 'Reset', 'repeat': 1}

# Test lệnh âm lượng
cmds = collect_commands("tăng âm lượng 30 phần trăm")
# Kết quả: [{"action":"volume_up_by", "data":{"pct":30}}]

# Test lệnh thoát hệ thống
cmds = collect_commands("tắt chương trình")
# Kết quả: [{"action":"exit", "data":{}}]
```

---

#### Ví dụ 4: Test `normalize_text` và `strip_accents`

```python
from voice_control import normalize_text, strip_accents

# Test normalize
print(normalize_text("Robot ơi hãy tiến lên hai mươi bước nhé"))
# Output: "tiến lên 20 bước"
# Giải thích: "Robot ơi", "hãy", "nhé" bị xóa; "hai mươi" → "20"

# Test strip accents
print(strip_accents("tiến lên"))
# Output: "tien len"
```

---

### 3.4 Danh Sách Lệnh Giọng Nói Hỗ Trợ

| Nhóm | Ví dụ Lệnh Nói | Motion / Action |
|---|---|---|
| **Di chuyển** | "tiến lên", "đi lùi", "rẽ trái", "rẽ phải" | Forward, Backward, TurnLeft, TurnRight |
| **Dừng** | "dừng lại", "đứng yên" | Stop + Reset |
| **Chào hỏi** | "xin chào", "hi", "hello" | Victory |
| **Nhảy múa** | "nhảy đi", "waka" | WakaWaka |
| **Thể thao** | "sút phải", "đá trái", "bắt bóng" | Football_RKick, Football_LKick... |
| **Chiến đấu** | "đấm thẳng", "tấn công" | RightHitForward |
| **Âm nhạc** | "bật nhạc", "tắt nhạc", "tăng âm lượng" | PlayMusic, StopMusic, VolumeUp |
| **Tiết kiệm** | "nghỉ ngơi", "thoát tiết kiệm năng lượng" | EnterEnergySavingSquat, Exit... |
| **Hệ thống** | "tắt chương trình" | exit |
| **Đa lệnh** | "tiến lên 3 bước **rồi** dừng lại" | Chuỗi lệnh tuần tự |

---

> [!TIP]
> Để thêm lệnh mới, chỉ cần thêm entry vào `MOTION_MAP` trong [voice_control.py](file:///c:/System/voice_control.py#L80-L230). Hệ thống sẽ **tự động** nhận dạng cả 3 chế độ: Exact Match, Fuzzy Match và Keyword Match mà không cần sửa code ở chỗ khác.
