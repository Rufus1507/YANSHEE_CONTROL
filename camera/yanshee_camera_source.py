import threading
import time
import requests
from typing import Callable, Optional, Tuple
from logs.logger import get_logger
from config import (
    YANSHEE_IP,
    YANSHEE_STREAM_PORT,
    YANSHEE_STREAM_TIMEOUT,
    YANSHEE_CAMERA_PROBE_TIMEOUT,
    CAMERA_RECONNECT_DELAY,
    AUTO_RECONNECT,
    YANSHEE_CAMERA_ENABLED,
)
from .camera_source import CameraSource

logger = get_logger(__name__)


class YansheeCameraSource(CameraSource):
    """Camera source that reads an MJPEG stream from a Yanshee robot.
    It runs a background thread that continuously pulls JPEG frames from the
    HTTP endpoint ``http://<YANSHEE_IP>:<YANSHEE_STREAM_PORT>/stream.mjpg``.
    The thread stores the latest JPEG and timestamp, updates FPS and latency,
    and emits EventBus events for health monitoring and automatic fallback.
    """

    def __init__(
        self,
        bus,
        force_enable: bool = False,
        probe_timeout: float = YANSHEE_CAMERA_PROBE_TIMEOUT,
        max_failures: Optional[int] = None,
        on_unavailable: Optional[Callable[[str], None]] = None,
    ):
        self.bus = bus
        self.force_enable = force_enable
        self.probe_timeout = probe_timeout
        self.max_failures = max_failures
        self.on_unavailable = on_unavailable

        self.running = False
        self._jpeg: Optional[bytes] = None
        self._ts: float = 0.0
        self._fps: float = 0.0
        self._latency: float = 0.0
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self._last_frame_ts: float = 0.0
        self._active_resp: Optional[requests.Response] = None

    def start(self) -> None:
        if not YANSHEE_CAMERA_ENABLED and not self.force_enable:
            logger.warning("Yanshee camera is disabled in config – not starting source.")
            return
        self.running = True
        self._thread = threading.Thread(target=self._stream_loop, daemon=True)
        self._thread.start()
        logger.info("YansheeCameraSource thread started.")

    def stop(self) -> None:
        self.running = False
        resp = self._active_resp
        if resp is not None:
            try:
                resp.close()
            except Exception:
                pass
            self._active_resp = None
        if self._thread and self._thread is not threading.current_thread():
            self._thread.join(timeout=2.0)
            self._thread = None
        self.bus.emit("CAMERA_STOPPED", {"source": "yanshee"})
        logger.info("YansheeCameraSource stopped.")

    def _stream_loop(self) -> None:
        url = f"http://{YANSHEE_IP}:{YANSHEE_STREAM_PORT}/stream.mjpg"
        has_connected_once = False
        failures = 0
        fallback_triggered = False

        while self.running:
            resp = None
            try:
                timeout = self.probe_timeout if not has_connected_once else YANSHEE_STREAM_TIMEOUT
                logger.info("Opening Yanshee MJPEG stream: {}", url)
                resp = requests.get(url, stream=True, timeout=timeout)
                self._active_resp = resp
                if resp.status_code != 200:
                    raise RuntimeError(f"Bad HTTP status {resp.status_code}")

                buffer = b""
                received_first_frame = False
                for chunk in resp.iter_content(chunk_size=1024):
                    if not self.running:
                        break
                    buffer += chunk
                    start = buffer.find(b"\xff\xd8")
                    if start == -1:
                        if len(buffer) > 65536:
                            buffer = buffer[-2:]
                        continue
                    end = buffer.find(b"\xff\xd9", start + 2)
                    if end != -1:
                        jpeg = buffer[start:end + 2]
                        buffer = buffer[end + 2:]
                        ts = time.time()
                        if not received_first_frame:
                            received_first_frame = True
                            has_connected_once = True
                            failures = 0
                            self.bus.emit("CAMERA_CONNECTED", {
                                "source": "yanshee",
                                "label": f"Camera Robot Yanshee ({YANSHEE_IP})",
                            })
                            self.bus.emit("CAMERA_STATUS", {
                                "status": "online",
                                "source": "yanshee",
                                "label": f"Camera Robot Yanshee ({YANSHEE_IP})",
                            })
                        with self._lock:
                            self._jpeg = jpeg
                            self._ts = ts
                            if self._last_frame_ts:
                                self._fps = 1.0 / max(ts - self._last_frame_ts, 0.001)
                            self._last_frame_ts = ts
                            self._latency = (time.time() - ts) * 1000.0

                if not self.running:
                    break
                raise RuntimeError("Luồng camera Yanshee đã đóng kết nối.")

            except Exception as exc:
                if not self.running:
                    break
                failures += 1
                logger.error("Yanshee stream error: {}", exc)

                if self.max_failures is not None and self.on_unavailable is not None:
                    # Nếu chưa từng kết nối được (luồng robot chưa bật), fallback ngay lập tức.
                    if not has_connected_once or failures >= self.max_failures:
                        fallback_triggered = True
                        self.running = False
                        self.on_unavailable(str(exc))
                        break

                self.bus.emit("CAMERA_ERROR", {"error": str(exc), "source": "yanshee"})
                if AUTO_RECONNECT and self.running:
                    self.bus.emit("CAMERA_RECONNECTING", {"source": "yanshee"})
                    for _ in range(int(CAMERA_RECONNECT_DELAY * 10)):
                        if not self.running:
                            break
                        time.sleep(0.1)
                else:
                    break
            finally:
                self._active_resp = None
                if resp is not None:
                    try:
                        resp.close()
                    except Exception:
                        pass

        if not fallback_triggered:
            self.bus.emit("CAMERA_DISCONNECTED", {"source": "yanshee"})

    def read(self) -> Optional[Tuple[bytes, float]]:
        with self._lock:
            if self._jpeg is None:
                return None
            return self._jpeg, self._ts

    def get_fps(self) -> float:
        return self._fps

    def get_latency(self) -> float:
        return self._latency
