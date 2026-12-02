# Hướng dẫn chạy Chế độ AI Yanshee trên Máy tính (Laptop / PC)

Tài liệu này hướng dẫn cách chạy và sử dụng hệ thống AI Trò chuyện & Điều khiển Tự nhiên trực tiếp trên máy tính cá nhân.

---

## 🌟 Các cải tiến đã hoàn thiện:
1. **Loa máy tính phát tức thì (`AUDIO_OUTPUT_MODE = "PC"`):**  
   Không còn bị trễ hay lỗi `[TTS-VN] Không thể kết nối SSH phát qua loa Robot` khi chưa cắm hoặc chưa bật Robot Yanshee.
2. **Kết nối 9Router local (`http://127.0.0.1:20128/v1`):**  
   Sử dụng model `gemini/gemini-3.5-flash-lite` với API key hợp lệ đã được kiểm tra phản hồi thành công 100%.
3. **Hai cách chạy AI tiện lợi:**  
   - Chạy riêng biệt AI trên máy tính qua file `run_ai.py`.  
   - Chạy toàn bộ hệ thống với chế độ AI khởi động ngay qua `python main.py --ai`.

---

## 🚀 Cách 1: Chạy riêng AI trên máy tính (Khuyên Dùng khi test AI)

Mở terminal tại thư mục dự án và chạy:
```powershell
python run_ai.py
```

Chương trình sẽ hiển thị menu:
- **Nhấn phím `1` (Mặc định):** Chế độ Chat bằng bàn phím. Bạn có thể gõ câu hỏi bất kỳ, AI sẽ trả lời và loa máy tính sẽ phát giọng nói tiếng Việt.
- **Nhấn phím `2`:** Chế độ Microphone. Bạn có thể nói tiếng Việt trực tiếp vào mic laptop, AI sẽ tự động lắng nghe và phản hồi.

---

## 🚀 Cách 2: Chạy cùng toàn bộ hệ thống `main.py`

Nếu bạn muốn mở cả Dashboard Web (cổng 8000) và điều khiển toàn hệ thống:

```powershell
# Khởi động trực tiếp vào chế độ AI:
python main.py --ai
```

*(Hoặc chạy `python main.py` rồi gõ phím `3` trên giao diện CLI hoặc bấm nút `Gemini AI` trên Web Dashboard `http://127.0.0.1:8000`).*

---

## ⚙️ Cấu hình trong `config.py`

```python
# Cấu hình 9Router:
_9ROUTER_HOST: str = "127.0.0.1"
_9ROUTER_PORT: int = 20128
LLM_BASE_URL: str = f"http://{_9ROUTER_HOST}:{_9ROUTER_PORT}/v1"
LLM_API_KEY: str = os.getenv("LLM_API_KEY") or "sk-e729cf37780514d3-zc5e97-1f20c724"
LLM_MODEL: str = os.getenv("LLM_MODEL") or "gemini/gemini-3.5-flash-lite"

# Cấu hình Loa:
AUDIO_OUTPUT_MODE: str = os.getenv("AUDIO_OUTPUT_MODE", "PC")  # "PC", "ROBOT", hoặc "BOTH"
```
