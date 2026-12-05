# 🧠 HƯỚNG DẪN CÀI ĐẶT & CHẠY CHẾ ĐỘ GEMINI AI TRÊN MỌI MÁY TÍNH

Tài liệu này hướng dẫn chi tiết cách thiết lập và vận hành bộ não **Gemini AI** (trò chuyện tự nhiên tiếng Việt + nhận diện ý định điều khiển Robot Yanshee) để **bất kỳ máy tính nào mới tải code về** (hoặc **AI Agent** đọc tài liệu này cùng [`README.md`](README.md)) đều có thể cài đặt và chạy thành công **100%**.

> **Điều kiện tiên quyết:** Đảm bảo bạn đã tạo `.venv` (Python **3.10** hoặc **3.11**, 64-bit) và cài đủ gói theo hướng dẫn trong [`README.md`](README.md) (`pip install -r requirements.txt` + `pip install websockets`).

---

## ⚙️ 1. Cơ chế hoạt động thực tế của Chế độ AI

Trong [`voice/gemini_ai_controller.py`](voice/gemini_ai_controller.py), hàm `_query_gemini_brain()` xử lý câu nói theo **3 tầng ưu tiên (Fallback tự động)**:

1. **Tầng 1 — 9Router Gateway (OpenAI-compatible):**
   - Gọi tới `LLM_BASE_URL` (mặc định `http://127.0.0.1:20128/v1/chat/completions`) với `LLM_API_KEY` và `LLM_MODEL`.
   - Nếu 9Router đang bật trên máy và key hợp lệ → trả về JSON `{"type": "action"|"chat", "motion": ..., "reply": ...}`.
2. **Tầng 2 — Google Gemini REST API trực tiếp (khi 9Router tắt / không cài 9Router):**
   - Nếu Tầng 1 lỗi hoặc `LLM_BASE_URL` để trống (`""`), hệ thống kiểm tra `GEMINI_API_KEY` (Google AI Studio API Key).
   - Nếu có `GEMINI_API_KEY`, hệ thống gọi trực tiếp endpoint Google Gemini `v1beta/models/{model}:generateContent` (thử lần lượt `fallback_models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]` tại dòng 603 của [`voice/gemini_ai_controller.py`](voice/gemini_ai_controller.py)).
3. **Tầng 3 — Bộ nhớ từ khóa cục bộ (`RobotMemory`):**
   - Nếu cả 9Router và `GEMINI_API_KEY` đều không khả dụng, hệ thống tự động tra cứu câu lệnh trong [`data/robot_memory.json`](data/robot_memory.json) (39 hành động, 171 từ khóa) để robot vẫn thực hiện được các lệnh cơ bản.

> [!IMPORTANT]
> **Lưu ý quan trọng về cấu hình Loa mặc định trong [`config.py`](config.py):**
> Giá trị mặc định trong [`config.py`](config.py) dòng 382 hiện đang là `AUDIO_OUTPUT_MODE = os.getenv("AUDIO_OUTPUT_MODE", "BOTH")` (phát cả Loa Robot qua SSH và Loa Máy tính).
> Nếu bạn chạy trên PC/Laptop **không nối Robot Yanshee**, hãy đặt **`AUDIO_OUTPUT_MODE=PC`** trong file `.env` (hoặc sửa trong [`config.py`](config.py)), nếu không mỗi lần AI trả lời sẽ bị trễ ~5 giây chờ timeout SSH và hiện cảnh báo `[TTS-VN] Không thể kết nối SSH phát qua loa Robot`.

---

## 🛠️ 2. Cài đặt trên Máy tính mới (Chọn 1 trong 2 Phương án)

Tạo file **`.env`** ở thư mục gốc dự án (`YANSHEE_CONTROL-main/.env`) theo một trong hai phương án dưới đây:

### 🔹 Phương án A (Khuyên dùng cho máy mới — Nhanh nhất, không cần Node.js / 9Router)
Dùng trực tiếp khóa **Google Gemini API** (miễn phí tại [Google AI Studio](https://aistudio.google.com/app/apikey)):

1. Tạo hoặc mở file `.env` ở thư mục gốc:
   ```env
   AUDIO_OUTPUT_MODE=PC
   GEMINI_API_KEY=AIza...key_google_ai_studio_cua_ban...
   ```
2. *(Khuyên dùng để không bị trễ timeout chờ 9Router)*: Mở [`config.py`](config.py) tại dòng 357 và đặt trống `LLM_BASE_URL`:
   ```python
   LLM_BASE_URL: str = ""
   ```
   *(Lưu ý: biến `LLM_BASE_URL` không đọc từ `.env`, nên nếu muốn bỏ qua hẳn bước thử kết nối 9Router cổng `20128` thì chỉnh trực tiếp dòng này trong `config.py`; nếu giữ nguyên cũng không sao, hệ thống sẽ tự fallback sang `GEMINI_API_KEY` sau khi kết nối cổng 20128 bị từ chối).*
3. **Lưu ý cho máy mới / AI Agent nếu gặp HTTP 404 từ Google Gemini REST API:**
   - Tại [`voice/gemini_ai_controller.py`](voice/gemini_ai_controller.py) dòng 603, danh sách model fallback mặc định là `["gemini-3.5-flash-lite", "gemini-3.8-flash"]`.
   - Khi chạy bài test ở Mục 3 bên dưới, nếu log báo `Google Gemini REST error 404`, hãy sửa dòng 603 sang model hợp lệ mà Google AI Studio của bạn đang hỗ trợ (ví dụ `["gemini-2.5-flash", "gemini-2.0-flash"]`).

### 🔹 Phương án B (Dùng 9Router Gateway Local — Cho phép chuyển đổi nhiều model/provider)
Nếu muốn chạy qua **9Router** tại `http://127.0.0.1:20128/v1`:

1. **Cài đặt Node.js LTS (nếu máy chưa có `node` / `npm`):**
   - Windows: có thể dùng file cài sẵn trong [`sim_yanshee (1)`](sim_yanshee%20%281%29) (`node-v24.17.0-x64.msi` nếu có) hoặc tải từ `https://nodejs.org`.
   - Kiểm tra: `node -v` và `npm -v`.
2. **Cài đặt và khởi chạy 9Router:**
   ```powershell
   npm install -g 9router
   9router
   ```
   *(Lệnh `9router` sẽ chạy server ở cổng `20128`; dùng `9router -p 20128 -n` nếu không muốn tự mở trình duyệt).*
3. **Lấy API Key trên 9Router của máy bạn:**
   - Mở trang quản trị 9Router trên trình duyệt, kết nối/đăng nhập provider (ví dụ Gemini), tạo API key và kiểm tra mã model đang khả dụng (ví dụ `gemini/gemini-3.5-flash-lite`).
4. **Cấu hình `.env`:**
   ```env
   AUDIO_OUTPUT_MODE=PC
   LLM_API_KEY=sk-...key_9router_cua_ban...
   LLM_MODEL=gemini/gemini-3.5-flash-lite
   ```
   > **Lưu ý bảo mật & đồng bộ:** Giá trị `LLM_API_KEY` ghi sẵn trong [`config.py`](config.py) là key của máy phát triển ban đầu. Trên máy tính khác chạy 9Router riêng, bạn **phải** thay bằng key do 9Router trên máy đó cấp (hoặc truyền qua `.env`).

---

## ✅ 3. Checklist Kiểm tra (Dành cho Human & AI Agent)

Trước khi sử dụng chính thức, hãy chạy lần lượt 2 lệnh kiểm tra sau (trên Linux/macOS thay `.\.venv\Scripts\python.exe` bằng `./.venv/bin/python`):

1. **Kiểm tra kết nối AI & định dạng JSON trả về (không cần Micro):**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 test_gemini_ai_controller.py
   ```
   **Kết quả đạt:** In ra câu trả lời tiếng Việt ở mục `chat` và `{'type': 'action', 'motion': 'RaiseRightHand', ...}` ở mục hành động, kết thúc với `HOÀN TẤT KIỂM TRA!`.

2. **Kiểm tra Microphone & nhận diện giọng nói tiếng Việt (nếu dùng chế độ nói Micro):**
   ```powershell
   .\.venv\Scripts\python.exe -X utf8 test_voice_mic.py
   ```
   **Kết quả đạt:** Mở được micro mặc định, hiệu chỉnh `energy_threshold` (150–350) và nhận diện được câu nói tiếng Việt. *(Nếu máy có nhiều micro và chọn nhầm mic, chỉnh `VOICE_MIC_INDEX` trong [`config.py`](config.py)).*

---

## 🚀 4. Hai cách chạy Chế độ AI

### Cách 1: Chạy riêng AI trên Máy tính (Khuyên dùng khi test nhanh AI)
Không mở Camera hay Web Dashboard — chỉ chạy tương tác AI & phát âm thanh:
```powershell
.\.venv\Scripts\python.exe -X utf8 run_ai.py
```
Chương trình hiển thị menu:
- **Nhấn phím `1` (Mặc định):** Chat bằng bàn phím. Gõ câu hỏi hoặc yêu cầu bất kỳ (ví dụ *"Giơ tay phải lên chào mọi người đi"*), AI trả lời trên terminal, hiển thị intent motion và phát giọng nói tiếng Việt qua loa máy tính. Gõ `exit`, `quit` hoặc `q` để thoát.
- **Nhấn phím `2`:** Nói tiếng Việt trực tiếp qua Microphone. Nhấn `Ctrl+C` để dừng.

### Cách 2: Chạy cùng toàn bộ Hệ thống & Web Dashboard (`main.py`)
Khi muốn mở cả Web Dashboard (`http://127.0.0.1:8000`), điều khiển Robot Yanshee thật và chuyển đổi qua lại giữa Face / Gesture / Gemini AI:
```powershell
# Khởi động trực tiếp vào chế độ Gemini AI:
.\.venv\Scripts\python.exe -X utf8 main.py --ai
```
*(Hoặc chạy `.\.venv\Scripts\python.exe -X utf8 main.py` rồi bấm nút **`Gemini AI (3)`** trên Web Dashboard `http://127.0.0.1:8000`, hoặc gõ **`3`** / **`ai`** trên terminal CLI).*

> **Lưu ý khi chuyển chế độ:** Khi bật chế độ Gemini AI trong `main.py`, [`mode_coordinator.py`](mode_coordinator.py) tự động tắt Camera FaceID và tạm dừng `VoiceController` (từ khóa thường) để `GeminiAIController` độc chiếm Microphone. Khi bạn chuyển về Face hoặc Gesture, `VoiceController` sẽ tự động được bật lại.

---

## ❓ 5. Xử lý sự cố thường gặp ở Chế độ AI

1. **Lỗi `UnicodeEncodeError: 'charmap' codec can't encode...` trên Windows khi chạy `run_ai.py` hoặc `test_gemini_ai_controller.py`:**
   - Luôn chạy kèm cờ `-X utf8` (ví dụ `.\.venv\Scripts\python.exe -X utf8 run_ai.py`).
2. **Mất ~5 giây mới nghe thấy AI nói và thấy cảnh báo `[TTS-VN] Không thể kết nối SSH phát qua loa Robot`:**
   - Do chưa đặt `AUDIO_OUTPUT_MODE=PC` trong `.env` (hoặc [`config.py`](config.py)). Hãy thêm `AUDIO_OUTPUT_MODE=PC` vào `.env` rồi chạy lại.
3. **AI luôn trả lời `"Xin lỗi bạn, hiện tại mạng đang bận, em chưa nghe rõ câu vừa rồi!"`:**
   - Kiểm tra theo thứ tự:
     1) Máy có kết nối Internet chưa?
     2) Nếu dùng 9Router: cửa sổ terminal chạy `9router` có đang mở ở cổng `20128` không, và `LLM_API_KEY` trong `.env` có đúng key của 9Router trên máy hiện tại không?
     3) Nếu dùng Google Gemini trực tiếp: đã điền `GEMINI_API_KEY` vào `.env` chưa, và tên model trong `fallback_models` ở [`voice/gemini_ai_controller.py`](voice/gemini_ai_controller.py#L603) có bị lỗi 404 không?
4. **Lỗi `No module named 'pygame'` hoặc không có tiếng khi AI trả lời:**
   - Chạy kiểm tra gói bằng lệnh Pre-flight trong [`README.md`](README.md), đảm bảo chạy đúng Python trong `.venv` (`.\.venv\Scripts\python.exe`) và đã cài `gTTS` + `pygame`.
5. **Lỗi `PyAudio` hoặc `Không mở được Micro` ở chế độ `[2]`:**
   - Windows: kiểm tra quyền truy cập Microphone trong Settings → Privacy → Microphone.
   - Ubuntu/macOS: đảm bảo đã cài `portaudio19-dev` / `portaudio` trước khi `pip install PyAudio`, sau đó chạy lại `test_voice_mic.py`.
