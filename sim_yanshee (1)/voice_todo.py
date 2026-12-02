
# coding: utf-8
"""
=== YANSHEE VOICE TODO LIST ===
File này chứa các hàm logic liên quan đến nhận diện giọng nói và khớp câu lệnh.
Học sinh cần hoàn thiện logic của các hàm này (thay thế ____________).
File này cần import speech_recognition để khởi tạo các lớp đối tượng cần thiết.
"""

import speech_recognition as sr

# ==============================================================================
# TỪ ĐIỂN ÁNH XẠ RÚT GỌN (7 ĐỘNG TÁC CHUẨN)
# ==============================================================================
MOTION_MAP = {
    "RaiseRightHand": {
        "giơ tay lên", "giơ tay", "tạm biệt"
    },
    "H_WaveRH": {
        "vẫn tay", "wave", "tạm biệt", "bye", "goodbye"
    },
    "Hug": {
        "ôm", "ôm đi"
    },
    # ================== DI CHUYỂN ==================
    "Forward": {
        "tiến", "tiến lên", "đi tới", "đi lên", "forward", "go forward", "tới", "lên"
    },
    "Backward": {
        "lùi", "đi lùi", "lùi lại", "bước lui", "back", "go back"
    },
    "TurnLeft": {
        "rẽ trái", "quay trái", "left", "turn left"
    },
    "TurnRight": {
        "rẽ phải", "quay phải", "right", "turn right"
    },
    "OneStepForward": {
        "bước tới", "bước lên"
    },
    "OneStepBackward": {
        "bước lùi"
    },
    "OneStepTurnLeft": {
        "xoay trái một bước"
    },
    "OneStepTurnRight": {
        "xoay phải một bước"
    },
    "OneStepMoveLeft": {
        "qua trái"
    },
    "OneStepMoveRight": {
        "qua phải"
    },
    "Move_fast": {
        "đi nhanh", "nhanh lên"
    },
    "Stop": {
        "dừng", "dừng lại", "stop", "đứng yên"
    },
    "Reset": {
        "reset", "đứng thẳng"
    },
    # ================== NĂNG LƯỢNG ==================
    "EnterEnergySavingSquat": {
        "nghỉ", "nghỉ ngơi", "nghỉ ngơi đi", "tiết kiệm năng lượng", "vào chế độ tiết kiệm năng lượng"
    },
    "ExitEnergySavingReset": {
        "dừng nghỉ", "dừng nghỉ đi", "dừng nghỉ ngơi", "thoát tiết kiệm năng lượng", "thoát chế độ tiết kiệm năng lượng"
    },
    # ================== ÂM THANH / NHẠC ==================
    "WakaWaka": {
        "nhảy", "nhảy waka", "waka", "nhảy đi", "nhảy lên"
    },
    "MerryChristmas": {
        "giáng sinh", "giáng sinh vui vẻ", "merry christmas"
    },
    "HappyBirthday": {
        "sinh nhật", "chúc mừng sinh nhật", "happy birthday"
    },
    "WeAreTakingOff": {
        "cất cánh", "cất cánh thôi", "cất cánh đi", "cất cánh lên", "We Are Taking Off"
    },
    "Victory": {
        "xin chào", "ăn mừng", "chào", "hi", "hello", "hey", "hey robot"
    },
    "GetupFront": {
        "ngã sấp đứng dậy", "ngã sấp đứng lên", "ngã sấp đứng dậy đi", "ngã sấp đứng dậy lên", "nằm sấp đứng dậy", "nằm sấp đứng lên", "nằm sấp đứng dậy đi", "nằm sấp đứng dậy lên", "lật lại", "lật người"
    },
    "GetupRear": {
        "ngã ngửa đứng dậy", "ngã ngửa đứng lên", "ngã ngửa đứng dậy đi", "ngã ngửa đứng dậy lên", "nằm ngửa đứng dậy", "nằm ngửa đứng lên", "nằm ngửa đứng dậy đi", "nằm ngửa đứng dậy lên", "ngồi dậy", "đứng dậy", "đứng lên"
    },
    "PushUp": {
        "hít đất", "hít đất đi", "hít đất lên", "hít đất đi lên", "chống đẩy", "chống đẩy đi", "chống đẩy lên", "chống đẩy đi lên"
    },
    "GetUp": {
        "Tập thể dục", "tập thể dục đi", "tập thể dục lên", "tập thể dục đi lên"
    },
    # ================== BÓNG ĐÁ ==================
    "Football_LKick": {
        "sút trái", "đá trái", "sút chân trái", "đá chân trái"
    },
    "Football_RKick": {
        "sút phải", "đá phải", "sút chân phải", "đá chân phải"
    },
    "Football_LShoot": {
        "dứt điểm trái", "sút mạnh trái", "sút bóng trái", "sút banh trái", "sút banh"
    },
    "Football_RShoot": {
        "dứt điểm phải", "sút mạnh phải", "sút bóng phải", "sút bóng", "đá bóng", "đá banh", "sút banh phải"
    },
    "GoalKeeper1": {
        "bắt bóng", "thủ môn bắt bóng", "bảo vệ khung thành", "bắt banh"
    },
    "GoalKeeper2": {
        "bắt bóng trên", "chuẩn bị bắt bóng", "thủ môn", "bắt banh trên"
    },
    "Football_LKeep": {
        "bắt bóng trái", "đổ người bên trái", "đổ người trái", "bắt banh trái"
    },
    "Football_RKeep": {
        "bắt bóng phải", "đổ người bên phải", "đổ người phải", "bắt banh phải"
    },
    "LeftTackle": {
        "xoạc bóng trái", "cướp bóng trái", "xoạc banh trái"
    },
    "RightTackle": {
        "xoạc bóng phải", "cướp bóng phải", "xoạc bóng", "xoạc banh phải"
    },
    "Left slide tackle": {
        "chồi bóng trái", "trượt bóng trái", "xoạc banh trái"
    },
    # ================== CHIẾN ĐẤU ==================
    "LeftSidePunch": {
        "đấm ngang trái", "đánh ngang trái", "đấm tay trái", "đánh tay trái"
    },
    "RightSidePunch": {
        "đấm ngang phải", "đánh ngang phải", "đấm tay phải", "đánh tay phải"
    },
    "LeftHitForward": {
        "đấm thẳng trái", "đánh thẳng trái", "tấn công trái"
    },
    "RightHitForward": {
        "đấm thẳng phải", "đánh thẳng phải", "tấn công phải", "đấm thẳng", "tấn công"
    },
    "PlayMusic": {
        "phát nhạc", "bật nhạc", "mở nhạc", "play music"
    },
    "StopMusic": {
        "tắt nhạc", "dừng nhạc", "stop music"
    },
    "VolumeUp": {
        "tăng âm lượng", "to lên", "lớn lên"
    },
    "VolumeDown": {
        "giảm âm lượng", "nhỏ lại"
    },
    "Mute": {
        "tắt âm thanh", "im lặng", "mute", "tắt tiếng", "tắt tiếng đi", "tắt tiếng lên"
    },
    "Unmute": {
        "bật âm thanh", "mở tiếng"
    },
}

def init_recognizer():
    """
    ==========================================
    MỤC TIÊU:
      Khởi tạo đối tượng nhận diện giọng nói (Recognizer).
    GỢI Ý THUẬT TOÁN:
      Sử dụng hàm khởi tạo của thư viện speech_recognition.
    LANDMARK/BIẾN CẦN DÙNG:
      Sử dụng lớp sr.Recognizer().
    ==========================================
    """
    return sr.Recognizer()


def get_microphone():
    """
    ==========================================
    MỤC TIÊU:
      Lấy đối tượng Microphone làm nguồn thu âm đầu vào.
    GỢI Ý THUẬT TOÁN:
      Khởi tạo Microphone từ thư viện speech_recognition.
    LANDMARK/BIẾN CẦN DÙNG:
      Sử dụng lớp sr.Microphone().
    ==========================================
    """
    return sr.Microphone()


def record_audio(recognizer, source):
    """
    ==========================================
    MỤC TIÊU:
      Ghi âm dữ liệu giọng nói từ Microphone nguồn.
    GỢI Ý THUẬT TOÁN:
      Gọi hàm lắng nghe của đối tượng recognizer truyền vào source.
    LANDMARK/BIẾN CẦN DÙNG:
      Sử dụng phương thức recognizer.listen(source, timeout=5, phrase_time_limit=5).
    ==========================================
    """
    return recognizer.listen(source, timeout=5, phrase_time_limit=5)


def recognize_speech_vietnamese(recognizer, audio):
    """
    ==========================================
    MỤC TIÊU:
      Sử dụng dịch vụ Google Speech Recognition để dịch âm thanh sang tiếng Việt.
    GỢI Ý THUẬT TOÁN:
      Gửi dữ liệu âm thanh tới Google API nhận dạng tiếng Việt.
    LANDMARK/BIẾN CẦN DÙNG:
      Sử dụng phương thức recognizer.recognize_google(audio, language="vi-VN").
    ==========================================
    """
    return recognizer.recognize_google(audio, language="vi-VN")


def get_action(text):
    """
    ==========================================
    MỤC TIÊU:
      Kiểm tra xem câu nói của người dùng có chứa từ khóa nào trong MOTION_MAP hay không.
    GỢI Ý THUẬT TOÁN:
      Duyệt qua từng cặp motion_name và bộ các cụm từ phrases trong MOTION_MAP. 
      Kiểm tra xem cụm từ phrase có tồn tại trong câu nói text_lower không.
    LANDMARK/BIẾN CẦN DÙNG:
      Vòng lặp lồng duyệt qua các từ khóa kích hoạt, so sánh phrase in text_lower.
    ==========================================
    """
    if not text:
        return None
    text_lower = text.lower().strip()

    for motion_name, phrases in MOTION_MAP.items():
        for phrase in phrases:
            if phrase in text_lower:
                return motion_name
    return None
