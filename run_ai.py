"""
run_ai.py — Chạy riêng Chế độ AI trên Máy tính (Laptop/PC)
===========================================================
- Sử dụng Micro máy tính & Loa máy tính (không phụ thuộc kết nối robot Yanshee).
- Kết nối tới 9Router (http://127.0.0.1:20128/v1) với model gemini/gemini-3.5-flash-lite.
- Tự động chuyển lời thoại thành tiếng Việt và phát qua loa PC.

Cách dùng:
    python run_ai.py
"""

import os
import sys
import time

# Đảm bảo đường dẫn import
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from config import LLM_BASE_URL, LLM_API_KEY, LLM_MODEL, AUDIO_OUTPUT_MODE
from voice.gemini_ai_controller import GeminiAIController
from voice.tts_engine import VietnameseTTS

class DummyEventBus:
    def emit(self, event, data=None): pass
    def on(self, event, callback): pass
    def subscribe(self, event, callback): pass

def main():
    print("=" * 65)
    print("      🤖  CHƯƠNG TRÌNH AI YANSHEE TRÊN MÁY TÍNH (PC)  🤖")
    print("=" * 65)
    print(f"[*] 9Router URL : {LLM_BASE_URL}")
    print(f"[*] Model       : {LLM_MODEL}")
    print(f"[*] Loa output  : {AUDIO_OUTPUT_MODE} (Phát song song cả Loa Robot và Loa Máy tính)")
    print("=" * 65)

    bus = DummyEventBus()
    controller = GeminiAIController(event_bus=bus)

    print("\n👉 Chọn chế độ bạn muốn sử dụng:")
    print("   [1] Chat bằng bàn phím (Gõ câu hỏi trên terminal)")
    print("   [2] Nói qua Microphone máy tính (Nói tiếng Việt trực tiếp)")
    
    try:
        choice = input("\nNhập lựa chọn [1 hoặc 2] (mặc định là 1): ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nThoát.")
        return

    if choice == "2":
        print("\n" + "─" * 65)
        print("🎤 KHỞI ĐỘNG MICROPHONE MÁY TÍNH...")
        print("👉 Hãy nói tiếng Việt vào micro (ví dụ: 'Chào bạn', 'Giơ tay phải lên')...")
        print("👉 Nhấn Ctrl+C để dừng.")
        print("─" * 65)
        controller.start()
        try:
            while controller.is_running:
                time.sleep(0.5)
        except KeyboardInterrupt:
            print("\n⏹️ Đang dừng Microphone...")
            controller.stop()
            print("Đã dừng.")
    else:
        print("\n" + "─" * 65)
        print("💬 CHẾ ĐỘ CHAT BÀN PHÍM TRÊN MÁY TÍNH")
        print("👉 Gõ câu hỏi hoặc câu lệnh tiếng Việt bất kỳ.")
        print("👉 Gõ 'exit', 'quit' hoặc 'q' để thoát.")
        print("─" * 65)
        while True:
            try:
                user_msg = input("\n[BẠN]: ").strip()
                if not user_msg:
                    continue
                if user_msg.lower() in ("exit", "quit", "q"):
                    print("Tạm biệt bạn!")
                    break

                print("[AI ĐANG SUY NGHĨ]...")
                res = controller._query_gemini_brain(user_msg)
                reply = res.get("reply", "")
                motion = res.get("motion")

                print(f"[YANSHEE]: {reply}")
                if motion:
                    print(f"[Ý ĐỊNH HÀNH ĐỘNG ROBOT]: 🎯 {motion}")

                # Phát âm thanh qua loa máy tính
                controller._tts.speak(reply)

            except (KeyboardInterrupt, EOFError):
                print("\nThoát.")
                break

if __name__ == "__main__":
    main()
