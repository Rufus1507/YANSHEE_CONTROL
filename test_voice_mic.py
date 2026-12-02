"""
test_voice_mic.py — Kiểm tra độ nhạy Micro và nhận diện giọng nói tiếng Việt
=============================================================================
Chạy lệnh:
    python test_voice_mic.py
"""

import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

import speech_recognition as sr
from config import VOICE_LANGUAGE, VOICE_MIC_INDEX
from voice.robot_memory import RobotMemory

def main():
    print("=" * 65)
    print("🎙️ KIỂM TRA ĐỘ NHẠY MICROPHONE & NHẬN DIỆN LỆNH TIẾNG VIỆT")
    print("=" * 65)

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 250
    recognizer.dynamic_energy_threshold = True
    recognizer.dynamic_energy_adjustment_damping = 0.15
    recognizer.dynamic_energy_ratio = 1.5
    recognizer.pause_threshold = 0.6
    recognizer.phrase_threshold = 0.25
    recognizer.non_speaking_duration = 0.4

    memory = RobotMemory()
    stats = memory.get_stats()
    print(f"[*] Bộ nhớ đã tải: {stats['total_motions']} hành động, {stats['total_keywords']} từ khóa.")

    try:
        mic = sr.Microphone(device_index=VOICE_MIC_INDEX)
    except Exception as e:
        print(f"❌ Không mở được Micro: {e}")
        return

    with mic as source:
        print("\n⏳ Đang đo tiếng ồn nền (1 giây)...")
        recognizer.adjust_for_ambient_noise(source, duration=1.0)
        if recognizer.energy_threshold > 500:
            recognizer.energy_threshold = 350
        elif recognizer.energy_threshold < 150:
            recognizer.energy_threshold = 200

        print(f"✅ Độ nhạy micro đã hiệu chỉnh: energy_threshold = {recognizer.energy_threshold:.0f}")
        print("   (Số càng nhỏ micro càng nhạy, 150-350 là mức tối ưu bắt giọng nói bình thường)")
        print("\n" + "─" * 65)
        print("🎤 SẴN SÀNG! Hãy nói một câu vào micro...")
        print("👉 Thử nói: 'chào bạn', 'nhảy đi', 'tiến lên', 'hít đất'...")
        print("👉 Nhấn Ctrl+C để dừng kiểm tra.")
        print("─" * 65)

        count = 0
        while count < 3:
            try:
                count += 1
                print(f"\n[Lần {count}/3] 🎧 Đang lắng nghe...")
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=6)
                print("⏳ Đang xử lý giọng nói...")
                text = recognizer.recognize_google(audio, language=VOICE_LANGUAGE)
                print(f"🗣️ BẠN NÓI: '{text}'")

                motion = memory.find_motion(text)
                if motion:
                    print(f"🎯 KHỚP HÀNH ĐỘNG ROBOT: ✅ {motion}")
                else:
                    print(f"❓ Không khớp từ khóa trong bộ nhớ (Hệ thống sẽ chuyển cho Gemini AI hiểu).")

            except sr.WaitTimeoutError:
                print("⚠️ Hết thời gian chờ (Không nghe thấy tiếng nói). Hãy nói to và gần mic hơn một chút.")
            except sr.UnknownValueError:
                print("⚠️ Không nghe rõ chữ (Có thể nói quá nhỏ hoặc bị lẫn tạp âm).")
            except Exception as e:
                print(f"⚠️ Lỗi: {e}")

    print("\n" + "=" * 65)
    print("🏁 Hoàn tất bài test Microphone!")
    print("=" * 65)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nĐã hủy bài test.")
