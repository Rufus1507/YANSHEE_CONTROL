import platform
import threading
import time
from typing import Dict, List, Optional, Tuple
import cv2

from config import (
    CAMERA_INDEX,
    CAMERA_MAX_SCAN_INDEX,
    FRAME_HEIGHT,
    FRAME_WIDTH,
    JPEG_QUALITY,
)
from logs.logger import get_logger
from .camera_source import CameraSource

logger = get_logger(__name__)


def format_local_camera_label(index: int) -> str:
    """Trả về nhãn hiển thị dễ hiểu cho camera trên máy tính."""
    if index == 0:
        return "Camera máy tính / Mặc định (Index 0)"
    return f"Webcam rời / USB (Index {index})"


def open_local_capture(index: int) -> Tuple[Optional[cv2.VideoCapture], Optional[Tuple[int, int]]]:
    """Mở camera cục bộ theo index và đọc thử 1 frame để xác nhận hoạt động."""
    backends = [cv2.CAP_DSHOW, cv2.CAP_ANY] if platform.system() == "Windows" else [cv2.CAP_ANY]

    for backend in backends:
        cap = cv2.VideoCapture(index) if backend == cv2.CAP_ANY else cv2.VideoCapture(index, backend)
        if not cap.isOpened():
            cap.release()
            continue

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        frame = None
        for _ in range(3):
            ok, candidate = cap.read()
            if ok and candidate is not None and candidate.size > 0:
                frame = candidate
                break
            time.sleep(0.05)

        if frame is not None:
            h, w = frame.shape[:2]
            return cap, (w, h)

        cap.release()

    return None, None


def probe_local_cameras(
    max_index: int = CAMERA_MAX_SCAN_INDEX,
    active_index: Optional[int] = None,
    active_resolution: Optional[Tuple[int, int]] = None,
) -> List[Dict]:
    """Quét các camera khả dụng trên máy tính (bỏ qua việc mở lại camera đang chạy)."""
    found: List[Dict] = []
    for idx in range(max_index + 1):
        if active_index is not None and idx == active_index:
            res_str = (
                f"{active_resolution[0]}x{active_resolution[1]}"
                if active_resolution
                else f"{FRAME_WIDTH}x{FRAME_HEIGHT}"
            )
            found.append({
                "index": idx,
                "label": format_local_camera_label(idx),
                "resolution": res_str,
                "active": True,
            })
            continue

        cap, res = open_local_capture(idx)
        if cap is not None:
            cap.release()
            found.append({
                "index": idx,
                "label": format_local_camera_label(idx),
                "resolution": f"{res[0]}x{res[1]}" if res else None,
                "active": False,
            })
    return found


class LocalCameraSource(CameraSource):
    """Nguồn camera cục bộ (webcam tích hợp laptop hoặc webcam USB gắn rời)."""

    def __init__(
        self,
        bus,
        camera_index: int = CAMERA_INDEX,
        strict_index: bool = False,
    ):
        self.bus = bus
        self.requested_index = camera_index
        self.strict_index = strict_index
        self.active_index: Optional[int] = None
        self.resolution: Optional[Tuple[int, int]] = None

        self.running = False
        self._jpeg: Optional[bytes] = None
        self._ts: float = 0.0
        self._fps: float = 0.0
        self._latency: float = 0.0
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self._last_frame_ts: float = 0.0
        self._ready_event = threading.Event()
        self._open_error: Optional[str] = None

    def start(self) -> None:
        self.running = True
        self._ready_event.clear()
        self._open_error = None
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        logger.info("LocalCameraSource thread started (requested_index={}).", self.requested_index)

    def wait_ready(self, timeout: float = 3.0) -> bool:
        """Chờ mở camera xong để lấy chính xác index và độ phân giải."""
        self._ready_event.wait(timeout=timeout)
        return self.active_index is not None

    def stop(self) -> None:
        self.running = False
        if self._thread and self._thread is not threading.current_thread():
            self._thread.join(timeout=2.5)
        self.bus.emit("CAMERA_STOPPED", {"source": "local", "camera_index": self.active_index})
        logger.info("LocalCameraSource stopped.")

    def _open_best_camera(self) -> Optional[cv2.VideoCapture]:
        if self.strict_index:
            candidates = [self.requested_index]
        else:
            candidates = [self.requested_index] + [
                i for i in range(CAMERA_MAX_SCAN_INDEX + 1) if i != self.requested_index
            ]

        for idx in candidates:
            if not self.running:
                return None
            cap, res = open_local_capture(idx)
            if cap is not None:
                self.active_index = idx
                self.resolution = res
                return cap

        return None

    def _capture_loop(self) -> None:
        cap = self._open_best_camera()
        if cap is None:
            msg = (
                f"Không thể mở camera cục bộ (Index {self.requested_index})"
                if self.strict_index
                else "Không tìm thấy webcam máy tính hoặc webcam rời nào khả dụng."
            )
            self._open_error = msg
            self._ready_event.set()
            logger.error(msg)
            self.bus.emit("CAMERA_ERROR", {"error": msg, "source": "local"})
            self.bus.emit("CAMERA_STATUS", {"status": "offline", "source": "local"})
            return

        label = format_local_camera_label(self.active_index)
        self._ready_event.set()
        logger.info("Đã mở {} (độ phân giải {}x{}).", label, self.resolution[0], self.resolution[1])
        self.bus.emit("CAMERA_CONNECTED", {
            "source": "local",
            "camera_index": self.active_index,
            "label": label,
        })
        self.bus.emit("CAMERA_STATUS", {
            "status": "online",
            "source": "local",
            "camera_index": self.active_index,
            "label": label,
        })

        encode_params = [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
        fail_count = 0

        try:
            while self.running:
                ok, frame = cap.read()
                if not ok or frame is None:
                    fail_count += 1
                    if fail_count >= 15:
                        logger.warning("Mất tín hiệu từ {}, thử mở lại...", label)
                        cap.release()
                        cap, _ = open_local_capture(self.active_index)
                        if cap is None:
                            self.bus.emit("CAMERA_ERROR", {
                                "error": f"Mất kết nối {label}",
                                "source": "local",
                            })
                            break
                        fail_count = 0
                    time.sleep(0.05)
                    continue

                fail_count = 0
                ret, buffer = cv2.imencode(".jpg", frame, encode_params)
                if not ret:
                    continue

                ts = time.time()
                jpeg_bytes = buffer.tobytes()
                with self._lock:
                    self._jpeg = jpeg_bytes
                    self._ts = ts
                    if self._last_frame_ts:
                        self._fps = 1.0 / max(ts - self._last_frame_ts, 0.001)
                    self._last_frame_ts = ts
                    self._latency = (time.time() - ts) * 1000.0
                time.sleep(0.005)
        finally:
            if cap is not None:
                cap.release()
            self.bus.emit("CAMERA_DISCONNECTED", {
                "source": "local",
                "camera_index": self.active_index,
                "label": label,
            })

    def read(self) -> Optional[Tuple[bytes, float]]:
        with self._lock:
            if self._jpeg is None:
                return None
            return self._jpeg, self._ts

    def get_fps(self) -> float:
        return self._fps

    def get_latency(self) -> float:
        return self._latency
