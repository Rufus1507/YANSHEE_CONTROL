from __future__ import annotations



from PIL import ImageFont

import os

try:

    from dotenv import load_dotenv

    load_dotenv()

except ImportError:

    load_dotenv = lambda: None

from pathlib import Path



BASE_DIR = Path(__file__).resolve().parent



# Camera settings

CAMERA_INDEX: int = 0          # 0: webcam máy tính mặc định, 1/2: webcam USB rời (chạy probe_cams.py để xem)

FRAME_WIDTH: int = 640        # Giảm từ 1280 → 640 để giảm lag

FRAME_HEIGHT: int = 480       # Giảm từ 720 → 480 để giảm lag

JPEG_QUALITY: int = 70        # Giảm nhẹ chất lượng JPEG để stream nhanh hơn

MAX_FAIL_FRAMES: int = 15



# Pipeline throttle — giới hạn số lần xử lý recognition/giây để tránh CPU quá tải

PIPELINE_PROCESS_MAX_FPS: int = 15   # Chỉ xử lý tối đa 15 frame/giây



# Dashboard settings

DASHBOARD_HOST: str = "127.0.0.1"

DASHBOARD_PORT: int = 8000



# Database settings

DATABASE_PATH: str = os.path.join(BASE_DIR, "data", "yanshee_faceid.db")



# ── Face Recognition Settings ─────────────────────────────────

FACE_EMBEDDING_DIM: int = 512

FACE_MODEL_NAME: str = "code_chay_512"



# Cosine similarity (Pearson Correlation) — Code Chay v2 + Robust Matcher + Zero Centering

# Nhờ kỹ thuật Zero-Centering, điểm người lạ sẽ rớt xuống cực thấp (< 0.70)

# Đặt ngưỡng 0.82 là siêu khắt khe, hoàn toàn miễn nhiễm với người lạ.

FACE_SIMILARITY_THRESHOLD: float = 0.88



# Khoảng cách tối thiểu giữa người giống nhất và người giống thứ 2

FACE_SIMILARITY_MARGIN: float = 0.020

FACE_MIN_DET_SCORE: float = 0.7           # Tăng độ tin cậy tối thiểu khi phát hiện mặt (từ 0.5 -> 0.7)



# Legacy Euclidean threshold (kept for reference, NOT used in new matcher)

FACE_THRESHOLD: float = 0.42



FACE_DETECTION_CONFIDENCE: float = 0.7  # Tăng lên 0.7 để chắc chắn bắt đúng khuôn mặt

UNKNOWN_COOLDOWN_SECONDS: int = 2        # Giảm cooldown để phản hồi khách lạ nhanh hơn

RECOGNITION_COOLDOWN_SECONDS: int = 2



# Registration

MAX_REGISTER_IMAGES_PER_USER: int = 20



# Smoothing & Consistency

REQUIRED_CONSISTENT_FRAMES: int = 5    # Tăng từ 2 lên 5 để kiểm tra kỹ lưỡng liên tục trước khi quyết định

FRAME_TOLERANCE: int = 1

LOW_CONFIDENCE_COOLDOWN_SECONDS: int = 2



# Stranger (Unknown face detected)

STRANGER_LABEL: str = "Khách Lạ"      # Hiển thị khi phát hiện mặt chưa đăng ký



# Face Quality — Khắt khe hơn để đảm bảo thấy rõ mặt mới cho qua

MIN_FACE_SIZE: int = 70              # Tăng từ 40 -> 70 để yêu cầu đứng gần và rõ mặt

MIN_FACE_QUALITY: float = 0.75       # Tăng từ 0.60 -> 0.75 để loại ảnh nhiễu/kém chất lượng

MIN_BLUR_THRESHOLD: float = 80.0     # Tăng từ 40 -> 80: mặt phải thật rõ, không bị mờ nhòe

MIN_BRIGHTNESS: float = 40.0         # Tăng từ 30 -> 40: yêu cầu ánh sáng tốt hơn

MAX_BRIGHTNESS: float = 240.0        # Tăng từ 230→240



# Registration-first workflow

REQUIRE_REGISTERED_USER_BEFORE_MAIN: bool = False

EXIT_IF_NO_REGISTERED_USERS: bool = False

SHUTDOWN_ON_UNKNOWN_USER: bool = False

UNKNOWN_CONFIRM_FRAMES: int = 10

UNKNOWN_SHUTDOWN_DELAY_SECONDS: int = 3



# Liveness settings

LIVENESS_ENABLED: bool = True

LIVENESS_TIMEOUT: int = 10  # seconds

LIVENESS_RANDOM_CHALLENGE_COUNT: int = 2

BLINK_REQUIRED_COUNT: int = 1



# Robot settings

ROBOT_ENABLED: bool = True

ROBOT_IP: str = "10.77.12.75" 

ROBOT_PORT: int = 9090

ROBOT_TIMEOUT: int = 3  # seconds

AUTO_RECONNECT: bool = True

GREETING_COOLDOWN_SECONDS: int = 10



# Role actions

# Motion names must match actual robot motions (from GET /v1/motions/list):

#   RaiseRightHand, Hug, Victory, Forward, PushUp, Reset, etc.

ROLE_ACTIONS = {

    "Admin": {

        "speech": "Hello admin {name}.",

        "motion": "RaiseRightHand"

    },

    "Teacher": {

        "speech": "Hello teacher {name}.",

        "motion": "Hug"

    },

    "Student": {

        "speech": "Hello student {name}.",

        "motion": "RaiseRightHand"

    },

    "Guest": {

        "speech": "Hello guest {name}.",

        "motion": "RaiseRightHand"

    },

    "Unknown": {

        "speech": "Sorry, I haven't recognized you yet",

        "motion": None

    },

    "Stranger": {

        "speech": "Hello stranger, you are not registered in the system, please register and try again..",

        "motion": None

    },

}



# Configs for Robot Reset

ROBOT_HOME_MOTION: str = "Reset"  # Verified from /v1/motions/list API

ROBOT_RESET_DELAY: float = 2.5    # Wait time (seconds) after greeting finishes before resetting





LOG_PATH: str = os.path.join(BASE_DIR, "logs", "system.log")



# ---------------------------------------------------

# Cấu hình camera Yanshee & fallback sang camera máy tính / webcam rời

YANSHEE_CAMERA_ENABLED: bool = True          # True: ưu tiên Yanshee; False: dùng trực tiếp camera máy tính/USB rời

CAMERA_AUTO_FALLBACK: bool = True            # True: tự chuyển sang cam máy tính/USB rời nếu luồng Yanshee chưa bật

USE_WEBCAM: bool = False                     # True: ép dùng trực tiếp webcam PC (tương đương YANSHEE_CAMERA_ENABLED = False)

YANSHEE_CAMERA_PROBE_TIMEOUT: float = 2.0    # timeout (s) kiểm tra luồng Yanshee trước khi fallback

YANSHEE_FALLBACK_RETRIES: int = 2            # số lần thử lại nếu luồng Yanshee bị ngắt giữa chừng trước khi fallback

CAMERA_MAX_SCAN_INDEX: int = 4               # quét index 0..4 để tìm webcam máy tính / webcam rời

YANSHEE_IP: str = ROBOT_IP                   # Tự động đồng bộ với ROBOT_IP

YANSHEE_STREAM_PORT: int = 8000              # cổng stream MJPEG

YANSHEE_STREAM_TIMEOUT: float = 5.0          # timeout kết nối HTTP (s)

YANSHEE_STREAM_RESOLUTION: str = "1280x720"   # chỉ dành cho diagnostic

CAMERA_RECONNECT_DELAY: int = 2               # delay khi reconnect

CAMERA_HEALTH_TIMEOUT: float = 0.5           # nếu không có frame trong thời gian này → error

MAX_FRAME_QUEUE: int = 2                      # giữ tối đa 2 frame (newest + backup)



# ── Enrollment auto-sampling (24 diverse samples) ─────────────────────────

# [CALIBRATION] Adjust based on how diverse the enrollment environment is.

ENROLLMENT_TARGET_SAMPLES: int = 24    # target number of diverse samples

ENROLLMENT_MAX_SAMPLES: int = 30       # hard cap to avoid bloat

ENROLLMENT_DUPLICATE_THRESHOLD: float = 0.93  # cosine-sim above = duplicate, skip

ENROLLMENT_CAPTURE_COOLDOWN: float = 0.4       # seconds between auto-captures



# ── Temporal voting ────────────────────────────────────────────────────────

# [CALIBRATION] Larger window = more stable but slower to confirm.

VOTING_WINDOW_SIZE: int = 7           # rolling history window per track

MIN_VOTES_TO_ACCEPT: int = 5          # min votes needed to confirm identity



# ── Multi-person tracking ──────────────────────────────────────────────────

# [CALIBRATION] Increase TRACK_MAX_MISSED_FRAMES if camera drops frames often.

TRACK_MAX_MISSED_FRAMES: int = 8      # frames without match before dropping track

TRACK_IOU_THRESHOLD: float = 0.25     # IoU threshold to re-associate existing track

TRACK_MAX_CENTER_DISTANCE: int = 120  # px — fallback when IoU is 0 (e.g. head turn)



# ── Quality gate ───────────────────────────────────────────────────────────

# [CALIBRATION] TOO_SMALL_FACE_THRESHOLD < MIN_FACE_SIZE must always hold.

TOO_SMALL_FACE_THRESHOLD: int = 50    # below = INSUFFICIENT_VISUAL_INFORMATION (not UNKNOWN)

MAX_HEAD_ROTATION_YAW: float = 40.0   # degrees — beyond = quality fail for recognition

MAX_HEAD_ROTATION_PITCH: float = 35.0 # degrees



# ── Liveness per track ─────────────────────────────────────────────────────

LIVENESS_PER_TRACK: bool = True        # each track has its own liveness state (always true)



# ── Voice Control (Feature 5) ─────────────────────────────────────────────

VOICE_ENABLED: bool = True             # Bật/tắt tính năng điều khiển giọng nói

VOICE_MIC_INDEX: int | None = None     # None = micro mặc định, hoặc số index cụ thể

VOICE_LANGUAGE: str = "vi-VN"          # Ngôn ngữ nhận diện giọng nói

VOICE_PHRASE_TIME_LIMIT: int = 8       # Thời gian tối đa thu âm (giây)

VOICE_LISTEN_TIMEOUT: int = 5          # Timeout chờ người nói (giây)



# ── LLM / 9Router Gateway ────────────────────────────────────────────────
# Đổi IP 9Router tại đây khi mạng thay đổi (ví dụ: 10.12.x.x, 192.168.x.x, ...)
# Để trống ("") hoặc đặt URL sai → tự động fallback sang Gemini Free API

load_dotenv()

# ⚠️ ĐỔI IP 9ROUTER TẠI ĐÂY nếu bạn đổi mạng:
_9ROUTER_HOST: str = "127.0.0.1"         # IP máy local (127.0.0.1 hoặc 10.66.12.15)
_9ROUTER_PORT: int = 20128                 # Port của 9Router

LLM_BASE_URL: str = f"http://{_9ROUTER_HOST}:{_9ROUTER_PORT}/v1"

# API Key của 9Router (dùng khi kết nối 9Router)
# Đặt key trực tiếp hoặc truyền qua biến môi trường LLM_API_KEY:
LLM_API_KEY: str = os.getenv("LLM_API_KEY") or "sk-e729cf37780514d3-zc5e97-1f20c724"

LLM_MODEL: str = os.getenv("LLM_MODEL") or "gemini/gemini-3.5-flash-lite"

# Timeout kết nối 9Router (giây) — ngắn để fallback nhanh khi 9Router offline
LLM_CONNECT_TIMEOUT: int = 5

# ── Google Gemini API (fallback khi 9Router offline) ─────────────────────
# Lấy API key miễn phí tại: https://aistudio.google.com/app/apikey
# Điền vào đây hoặc đặt biến môi trường GEMINI_API_KEY
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY") or ""



# ── Vietnamese TTS (Feature 7) ────────────────────────────────────────────

VN_TTS_ENABLED: bool = True            # Bật/tắt TTS tiếng Việt

# ── Cấu hình Loa (PC vs Robot) ────────────────────────────────────────────

# Chỉ cần thay đổi dòng dưới đây: "PC" (Chỉ loa PC), "ROBOT" (Chỉ loa Robot), hoặc "BOTH" (Phát cả hai)
AUDIO_OUTPUT_MODE: str = os.getenv("AUDIO_OUTPUT_MODE", "BOTH")



# Flags điều khiển loa dựa trên AUDIO_OUTPUT_MODE

PLAY_AUDIO_ON_ROBOT: bool = AUDIO_OUTPUT_MODE.upper() in ("ROBOT", "BOTH")

PLAY_AUDIO_ON_PC: bool = AUDIO_OUTPUT_MODE.upper() in ("PC", "BOTH")

PLAY_AUDIO_BOTH: bool = AUDIO_OUTPUT_MODE.upper() == "BOTH"



ROBOT_SSH_USER: str = "pi"             # SSH username cho Yanshee

ROBOT_SSH_PASS: str = "raspberry"      # SSH password cho Yanshee

ROBOT_SSH_PORT: int = 22               # SSH port



# ── Smart Memory (Feature 6) ──────────────────────────────────────────────

ROBOT_MEMORY_PATH: str = os.path.join(BASE_DIR, "data", "robot_memory.json")



# ── Feature 12: Robot Audio Stream (Stream âm thanh từ Robot về PC) ───────

ROBOT_AUDIO_STREAM_ENABLED: bool = True

ROBOT_AUDIO_CAPTURE_CMD: str = "parec --raw --format=s16le --rate=16000 --channels=1 2>/dev/null || arecord -f S16_LE -r 16000 -c 1 -t raw 2>/dev/null"

ROBOT_AUDIO_SAMPLE_RATE: int = 16000

ROBOT_AUDIO_CHANNELS: int = 1

ROBOT_AUDIO_CHUNK_BYTES: int = 2048



# ── Gesture Control (Feature 11 — Nhận diện cử chỉ tay/pose) ─────────────

GESTURE_ENABLED: bool = False          # Mặc định TẮT — dùng: python main.py --gesture để bật

GESTURE_CAMERA_INDEX: str | int = CAMERA_INDEX if (USE_WEBCAM or not YANSHEE_CAMERA_ENABLED) else f"http://{YANSHEE_IP}:{YANSHEE_STREAM_PORT}/stream.mjpg"

GESTURE_COOLDOWN_SEC: float = 3.0      # Thời gian phong ấn giữa 2 lệnh cử chỉ liên tiếp

