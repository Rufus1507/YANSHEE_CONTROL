"""Quét và kiểm tra các webcam cục bộ / webcam USB gắn rời khả dụng trên máy tính."""
import sys
import os
import cv2

_PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from config import CAMERA_MAX_SCAN_INDEX
from camera.local_camera_source import format_local_camera_label, open_local_capture


def test_cameras():
    print(f"Scanning local cameras (index 0..{CAMERA_MAX_SCAN_INDEX})...")
    found_any = False
    for i in range(CAMERA_MAX_SCAN_INDEX + 1):
        cap, res = open_local_capture(i)
        if cap is None:
            print(f"  [Index {i}] Không khả dụng.")
            continue

        found_any = True
        w, h = res if res else (0, 0)
        print(f"  [Index {i}] Đang hoạt động — {format_local_camera_label(i)} | Độ phân giải: {w}x{h}")
        cap.release()

    if not found_any:
        print("Không tìm thấy webcam máy tính hoặc webcam USB gắn rời nào.")


if __name__ == "__main__":
    test_cameras()
