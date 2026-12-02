"""
Test script kiểm tra LLM qua 9Router:
- URL: http://127.0.0.1:20128/v1
- Model: gemini/gemini-3.5-flash-lite
- Key: sk-e729cf37780514d3-zc5e97-1f20c724
"""
import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from config import LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
from voice.gemini_ai_controller import GeminiAIController

print("=" * 60)
print(f"[*] Cấu hình hiện tại:")
print(f"    - Base URL:  {LLM_BASE_URL}")
print(f"    - API Key:   {LLM_API_KEY}")
print(f"    - Model:     {LLM_MODEL}")
print("=" * 60)

class DummyBus:
    def publish(self, *args, **kwargs): pass
    def subscribe(self, *args, **kwargs): pass

bus = DummyBus()
controller = GeminiAIController(event_bus=bus)

test_questions = [
    "Xin chào bạn, bạn là ai và bạn làm được gì?",
    "Giơ tay phải lên chào mọi người đi!",
]

for q in test_questions:
    print(f"\n[USER]: {q}")
    print("[BOT ĐANG TRUY VẤN 9ROUTER]...")
    res = controller._query_gemini_brain(q)
    print(f"[KẾT QUẢ TRẢ VỀ]:\n{res}")

print("\n" + "=" * 60)
print("[*] HOÀN TẤT KIỂM TRA!")
print("=" * 60)
