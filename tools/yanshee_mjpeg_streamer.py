"""
YANSHEE MJPEG STREAMER (CHẠY TRÊN ROBOT YANSHEE)

Script này cần được copy lên Raspberry Pi của Robot Yanshee (/home/pi/yanshee_mjpeg_streamer.py)
để mở luồng stream camera nội bộ ra mạng LAN khi bạn chủ động kích hoạt qua SSH.

Cách sử dụng:
1. Cài đặt (1 lần):
   - SSH vào robot: ssh pi@<ROBOT_IP>
   - Cài thư viện: pip install opencv-python Flask
   - Copy script này vào /home/pi/yanshee_mjpeg_streamer.py
2. Mỗi lần muốn stream camera về máy tính, mở 1 cửa sổ CMD/PowerShell và chạy:
   ssh -t pi@<ROBOT_IP> "python3 /home/pi/yanshee_mjpeg_streamer.py"
3. Nhấn Ctrl + C hoặc đóng cửa sổ CMD/PowerShell để dừng stream và trả camera cho App Yanshee.

Mặc định stream sẽ mở ở: http://<ROBOT_IP>:8000/stream.mjpg
"""

import os
import signal
import threading
import time
import cv2
# pyrefly: ignore[missing-import]
from flask import Flask, Response

app = Flask(__name__)
lock = threading.Lock()
current_frame = None
stop_event = threading.Event()
capture_thread = None


def safe_print(msg: str) -> None:
    """In log an toàn ngay cả khi PTY/SSH đã đóng."""
    try:
        print(msg, flush=True)
    except OSError:
        pass


def capture_loop() -> None:
    global current_frame
    camera = None
    for _ in range(3):
        if stop_event.is_set():
            return
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            camera = cap
            break
        cap.release()
        stop_event.wait(0.5)

    if camera is None:
        safe_print("Lỗi: Không thể mở camera (/dev/video0). Hãy đóng camera trên App Yanshee rồi thử lại!")
        os._exit(1)

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_FPS, 30)

    safe_print("Camera Yanshee đã mở. Đang phát luồng tại /stream.mjpg (Ctrl+C để dừng)...")

    try:
        while not stop_event.is_set():
            success, frame = camera.read()
            if success:
                # Nén thành JPEG để stream
                ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
                if ret:
                    with lock:
                        current_frame = buffer.tobytes()
            else:
                stop_event.wait(0.1)
    finally:
        camera.release()
        safe_print("Đã đóng camera và trả lại cho App Yanshee.")


def generate_mjpeg():
    while not stop_event.is_set():
        with lock:
            frame = current_frame
        if frame is None:
            stop_event.wait(0.1)
            continue

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

        # Hạn chế loop quá nhanh
        stop_event.wait(1 / 30.0)


@app.route('/stream.mjpg')
def video_feed():
    return Response(generate_mjpeg(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/')
def index():
    return "Yanshee Camera MJPEG Streamer is running. Stream at /stream.mjpg"


def handle_exit(signum, frame) -> None:
    if stop_event.is_set():
        return
    stop_event.set()
    safe_print("\nĐang dừng camera stream...")
    if capture_thread is not None:
        capture_thread.join(timeout=2.0)
    os._exit(0)


if __name__ == '__main__':
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)
    if hasattr(signal, 'SIGHUP'):
        signal.signal(signal.SIGHUP, handle_exit)

    # Khởi động luồng đọc camera ngầm
    capture_thread = threading.Thread(target=capture_loop, daemon=True)
    capture_thread.start()

    # Khởi động web server Flask ở port 8000, lắng nghe mọi IP (0.0.0.0)
    safe_print("Khởi động MJPEG Stream Server tại cổng 8000...")
    app.run(host='0.0.0.0', port=8000, debug=False, threaded=True, use_reloader=False)
