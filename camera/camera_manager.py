import asyncio
import threading
from typing import Dict, Optional, Tuple
import cv2
import numpy as np
import requests

from logs.logger import get_logger
from events.event_bus import EventBus
from config import (
    CAMERA_AUTO_FALLBACK,
    CAMERA_INDEX,
    CAMERA_MAX_SCAN_INDEX,
    USE_WEBCAM,
    YANSHEE_CAMERA_ENABLED,
    YANSHEE_CAMERA_PROBE_TIMEOUT,
    YANSHEE_FALLBACK_RETRIES,
    YANSHEE_IP,
    YANSHEE_STREAM_PORT,
)

# Local imports of the abstraction
from .camera_source import CameraSource
from .local_camera_source import (
    LocalCameraSource,
    format_local_camera_label,
    open_local_capture,
    probe_local_cameras,
)
from .yanshee_camera_source import YansheeCameraSource

logger = get_logger(__name__)


class CameraManager:
    """Quản lý đa nguồn camera và cung cấp khung hình cho pipeline/dashboard.

    Hỗ trợ 3 chế độ:
    - ``auto``: Ưu tiên luồng Yanshee MJPEG; nếu luồng Yanshee chưa bật hoặc mất kết nối,
      tự động chuyển sang camera máy tính hoặc webcam USB gắn rời.
    - ``yanshee``: Chỉ dùng camera robot Yanshee.
    - ``local``: Dùng trực tiếp camera máy tính hoặc webcam USB gắn rời theo ``CAMERA_INDEX``.
    """

    def __init__(self, bus: EventBus):
        self.bus = bus
        self.running = False
        self._source: Optional[CameraSource] = None
        self._switch_lock = threading.Lock()
        self._external_active: bool = False

        if YANSHEE_CAMERA_ENABLED and not USE_WEBCAM:
            self.mode = "auto" if CAMERA_AUTO_FALLBACK else "yanshee"
        else:
            self.mode = "local"

        self.requested_camera_index: int = CAMERA_INDEX
        self.strict_local_index: bool = False
        self.active_source_type: str = "yanshee" if self.mode != "local" else "local"
        self.active_camera_index: Optional[int] = None if self.mode != "local" else CAMERA_INDEX
        self.active_source_label: str = (
            f"Camera Robot Yanshee ({YANSHEE_IP})"
            if self.mode != "local"
            else format_local_camera_label(CAMERA_INDEX)
        )

        # Lưu JPEG mới nhất cho dashboard /video_feed (thread-safe qua GIL)
        self._latest_jpeg: Optional[bytes] = None

        # Metrics
        self.fps: float = 0.0
        self.latency: float = 0.0

    def get_source_info(self) -> Dict:
        return {
            "mode": self.mode,
            "source": self.active_source_type,
            "camera_index": self.active_camera_index,
            "label": self.active_source_label,
        }

    def _emit_source_changed(self, reason: Optional[str] = None) -> None:
        payload = self.get_source_info()
        if reason:
            payload["reason"] = reason
        self.bus.emit("CAMERA_SOURCE_CHANGED", payload)

    def _configure_source_metadata_locked(
        self,
        mode: str,
        camera_index: int = CAMERA_INDEX,
        strict_index: bool = False,
        reason: Optional[str] = None,
    ) -> Dict:
        self.mode = mode
        self.requested_camera_index = camera_index
        self.strict_local_index = strict_index
        if mode == "local":
            self.active_source_type = "local"
            self.active_camera_index = camera_index
            self.active_source_label = format_local_camera_label(camera_index)
        else:
            self.active_source_type = "yanshee"
            self.active_camera_index = None
            self.active_source_label = f"Camera Robot Yanshee ({YANSHEE_IP})"
        self._emit_source_changed(reason=reason)
        return self.get_source_info()

    def set_source_preference(
        self,
        mode: str,
        camera_index: Optional[int] = None,
        reason: Optional[str] = "Đã chuyển nguồn camera theo lựa chọn người dùng.",
    ) -> Dict:
        """Cập nhật chế độ/chỉ số camera mong muốn mà không mở capture trực tiếp."""
        if mode not in ("auto", "yanshee", "local"):
            raise ValueError(f"Chế độ camera không hợp lệ: {mode}")
        target_idx = CAMERA_INDEX if camera_index is None else int(camera_index)
        strict_idx = mode == "local" and camera_index is not None
        with self._switch_lock:
            return self._configure_source_metadata_locked(
                mode=mode,
                camera_index=target_idx,
                strict_index=strict_idx,
                reason=reason,
            )

    def set_external_active(self, active: bool) -> None:
        """Đánh dấu có module ngoài (như Gesture) đang giữ thiết bị camera."""
        self._external_active = active

    def fallback_external_to_local(self, reason: str) -> int:
        """Fallback cho consumer ngoài (Gesture mode) từ Yanshee sang webcam cục bộ."""
        with self._switch_lock:
            req_idx = self.requested_camera_index
        fallback_idx = self._find_first_local_index(req_idx, strict=False)
        with self._switch_lock:
            self.active_source_type = "local"
            self.active_camera_index = fallback_idx
            self.active_source_label = format_local_camera_label(fallback_idx)
            self._emit_source_changed(reason=reason)
            return fallback_idx

    def _probe_yanshee_stream(self) -> bool:
        url = f"http://{YANSHEE_IP}:{YANSHEE_STREAM_PORT}/stream.mjpg"
        try:
            with requests.get(url, stream=True, timeout=YANSHEE_CAMERA_PROBE_TIMEOUT) as resp:
                return resp.status_code == 200
        except Exception:
            return False

    def resolve_capture_target(self) -> Tuple[str | int, Dict]:
        """Xác định nguồn VideoCapture thực tế (URL Yanshee hoặc index local) cho Gesture mode."""
        with self._switch_lock:
            mode = self.mode
            req_idx = self.requested_camera_index
            strict_idx = self.strict_local_index

        url = f"http://{YANSHEE_IP}:{YANSHEE_STREAM_PORT}/stream.mjpg"

        if mode == "yanshee":
            with self._switch_lock:
                self.active_source_type = "yanshee"
                self.active_camera_index = None
                self.active_source_label = f"Camera Robot Yanshee ({YANSHEE_IP})"
                self._emit_source_changed()
                return url, self.get_source_info()

        if mode == "auto":
            if self._probe_yanshee_stream():
                with self._switch_lock:
                    self.active_source_type = "yanshee"
                    self.active_camera_index = None
                    self.active_source_label = f"Camera Robot Yanshee ({YANSHEE_IP})"
                    self._emit_source_changed()
                    return url, self.get_source_info()

            logger.warning(
                "Luồng camera Yanshee chưa bật ({}). Tự động chuyển sang camera máy tính / webcam rời cho Gesture.",
                url,
            )
            resolved_idx = self._find_first_local_index(req_idx, strict=False)
            with self._switch_lock:
                self.active_source_type = "local"
                self.active_camera_index = resolved_idx
                self.active_source_label = format_local_camera_label(resolved_idx)
                self._emit_source_changed(
                    reason="Luồng Yanshee chưa bật — đã tự động chuyển sang camera máy tính / webcam rời."
                )
                return resolved_idx, self.get_source_info()

        # mode == "local"
        resolved_idx = req_idx if strict_idx else self._find_first_local_index(req_idx, strict=False)
        with self._switch_lock:
            self.active_source_type = "local"
            self.active_camera_index = resolved_idx
            self.active_source_label = format_local_camera_label(resolved_idx)
            self._emit_source_changed()
            return resolved_idx, self.get_source_info()

    @staticmethod
    def _find_first_local_index(preferred_index: int, strict: bool = False) -> int:
        if strict:
            return preferred_index
        candidates = [preferred_index] + [
            i for i in range(CAMERA_MAX_SCAN_INDEX + 1) if i != preferred_index
        ]
        for idx in candidates:
            cap, _ = open_local_capture(idx)
            if cap is not None:
                cap.release()
                return idx
        return preferred_index

    def _start_source_locked(
        self,
        mode: str,
        camera_index: int = CAMERA_INDEX,
        strict_index: bool = False,
        reason: Optional[str] = None,
    ) -> Dict:
        old_source = self._source
        self._source = None
        self._latest_jpeg = None
        self.fps = 0.0
        self.latency = 0.0

        if old_source is not None:
            old_source.stop()

        self.requested_camera_index = camera_index
        self.strict_local_index = strict_index

        if mode == "local":
            local_src = LocalCameraSource(
                self.bus,
                camera_index=camera_index,
                strict_index=strict_index,
            )
            local_src.start()
            opened = local_src.wait_ready(timeout=3.0)
            resolved_idx = local_src.active_index if opened else camera_index
            self._source = local_src
            self.active_source_type = "local"
            self.active_camera_index = resolved_idx
            self.active_source_label = format_local_camera_label(resolved_idx)
        elif mode == "yanshee":
            yanshee_src = YansheeCameraSource(
                self.bus,
                force_enable=True,
                probe_timeout=YANSHEE_CAMERA_PROBE_TIMEOUT,
            )
            yanshee_src.start()
            self._source = yanshee_src
            self.active_source_type = "yanshee"
            self.active_camera_index = None
            self.active_source_label = f"Camera Robot Yanshee ({YANSHEE_IP})"
        else:
            # mode == "auto": ưu tiên Yanshee, tự động chuyển qua cam máy tính nếu chưa bật
            yanshee_src = YansheeCameraSource(
                self.bus,
                force_enable=True,
                probe_timeout=YANSHEE_CAMERA_PROBE_TIMEOUT,
                max_failures=YANSHEE_FALLBACK_RETRIES,
                on_unavailable=self._handle_yanshee_unavailable,
            )
            yanshee_src.start()
            self._source = yanshee_src
            self.active_source_type = "yanshee"
            self.active_camera_index = None
            self.active_source_label = f"Camera Robot Yanshee ({YANSHEE_IP})"

        self._emit_source_changed(reason=reason)
        return self.get_source_info()

    def _handle_yanshee_unavailable(self, err_msg: str) -> None:
        """Tự động chuyển qua camera máy tính / webcam rời khi luồng Yanshee không khả dụng."""
        if not self.running or self.mode != "auto":
            return

        logger.warning(
            "Luồng camera Yanshee không bật hoặc mất kết nối ({}). "
            "Tự động chuyển sang camera máy tính / webcam rời.",
            err_msg,
        )

        def _fallback():
            with self._switch_lock:
                if not self.running or self.mode != "auto" or self.active_source_type == "local":
                    return
                self._start_source_locked(
                    mode="local",
                    camera_index=self.requested_camera_index,
                    strict_index=False,
                    reason="Luồng Yanshee chưa bật — đã tự động chuyển sang camera máy tính / webcam rời.",
                )

        threading.Thread(target=_fallback, daemon=True).start()

    def switch_source(self, mode: str, camera_index: Optional[int] = None) -> Dict:
        """Chuyển đổi nguồn camera lúc hệ thống đang chạy (từ Dashboard hoặc code)."""
        if mode not in ("auto", "yanshee", "local"):
            raise ValueError(f"Chế độ camera không hợp lệ: {mode}")

        target_idx = CAMERA_INDEX if camera_index is None else int(camera_index)
        strict_idx = mode == "local" and camera_index is not None

        with self._switch_lock:
            self.mode = mode
            if self.running:
                return self._start_source_locked(
                    mode=mode,
                    camera_index=target_idx,
                    strict_index=strict_idx,
                    reason="Đã chuyển nguồn camera theo lựa chọn người dùng.",
                )
            return self._configure_source_metadata_locked(
                mode=mode,
                camera_index=target_idx,
                strict_index=strict_idx,
                reason="Đã chuyển nguồn camera theo lựa chọn người dùng.",
            )

    def list_available_cameras(self) -> Dict:
        """Liệt kê nguồn camera Yanshee và các webcam cục bộ đang gắn trên máy tính."""
        active_idx = None
        active_res = None
        if self.active_source_type == "local":
            if isinstance(self._source, LocalCameraSource):
                active_idx = self._source.active_index
                active_res = self._source.resolution
            elif self._external_active:
                active_idx = self.active_camera_index

        local_cams = probe_local_cameras(
            max_index=CAMERA_MAX_SCAN_INDEX,
            active_index=active_idx,
            active_resolution=active_res,
        )
        return {
            "current": self.get_source_info(),
            "local_cameras": local_cams,
            "yanshee": {
                "ip": YANSHEE_IP,
                "port": YANSHEE_STREAM_PORT,
                "label": f"Camera Robot Yanshee ({YANSHEE_IP})",
            },
        }

    # ---------------------------------------------------------------------
    # Internal coroutine: liên tục đọc JPEG từ source, decode, emit frame
    # ---------------------------------------------------------------------
    async def _poll_source(self) -> None:
        """Đọc JPEG liên tục từ CameraSource, decode thành numpy frame,
        lưu JPEG cho dashboard, và emit FRAME_READY cho pipeline.
        Chỉ emit khi có frame MỚI (timestamp thay đổi)."""
        _last_ts: float = 0.0
        _last_source_obj = None
        try:
            while self.running:
                source = self._source
                if source is None:
                    await asyncio.sleep(0.1)
                    continue

                if source is not _last_source_obj:
                    _last_source_obj = source
                    _last_ts = 0.0

                data = source.read()
                if data is None:
                    await asyncio.sleep(0.05)
                    continue

                jpeg, ts = data

                # Bỏ qua nếu frame chưa đổi (tránh emit lặp cùng 1 frame)
                if ts == _last_ts:
                    await asyncio.sleep(0.01)
                    continue
                _last_ts = ts

                # Cập nhật metric
                self.fps = source.get_fps()
                self.latency = source.get_latency()

                # Lưu JPEG cho dashboard
                self._latest_jpeg = jpeg

                # Decode JPEG → numpy frame cho pipeline
                frame = self._decode_jpeg(jpeg)
                if frame is None:
                    await asyncio.sleep(0.01)
                    continue

                self.bus.emit("FRAME_READY", {"frame": frame, "fps": self.fps})
                await asyncio.sleep(0)
        except asyncio.CancelledError:
            pass

    @staticmethod
    def _decode_jpeg(jpeg_bytes: bytes) -> Optional[np.ndarray]:
        """Decode JPEG bytes thành numpy BGR frame."""
        try:
            arr = np.frombuffer(jpeg_bytes, dtype=np.uint8)
            frame = cv2.imdecode(arr, cv2.IMREAD_COLOR)
            return frame
        except Exception:
            return None

    # ---------------------------------------------------------------------
    # Public API
    # ---------------------------------------------------------------------
    async def run(self) -> None:
        """Khởi động nguồn camera và bắt đầu polling.
        Hàm này được gọi trong vòng lặp asyncio của main.py.
        """
        self.running = True
        with self._switch_lock:
            init_mode = self.mode
            init_idx = self.requested_camera_index
            init_strict = self.strict_local_index
        await asyncio.to_thread(self._init_start, init_mode, init_idx, init_strict)
        logger.info("Camera source started (mode={}, active={}).", self.mode, self.active_source_label)

        poll_task = asyncio.create_task(self._poll_source())
        try:
            while self.running:
                await asyncio.sleep(0.5)
        except asyncio.CancelledError:
            pass
        finally:
            self.running = False
            await asyncio.to_thread(self._stop_active_source)
            if poll_task and not poll_task.done():
                poll_task.cancel()
                try:
                    await poll_task
                except asyncio.CancelledError:
                    pass
            logger.info("CameraManager stopped.")

    def _init_start(self, init_mode: str, init_idx: int, init_strict: bool) -> None:
        with self._switch_lock:
            self._start_source_locked(
                mode=init_mode,
                camera_index=init_idx,
                strict_index=init_strict,
            )

    def _stop_active_source(self) -> None:
        with self._switch_lock:
            if self._source is not None:
                self._source.stop()
                self._source = None

    # ---------------------------------------------------------------------
    # Các hàm được dashboard / pipeline / gesture gọi
    # ---------------------------------------------------------------------
    def get_latest_jpeg(self) -> Optional[bytes]:
        """Lấy JPEG mới nhất (sync, dùng cho dashboard /video_feed)."""
        return self._latest_jpeg

    def set_external_jpeg(self, jpeg: bytes, fps: float = 0.0) -> None:
        """Cập nhật JPEG từ module bên ngoài (ví dụ Gesture Control) và thông báo cho Dashboard."""
        self._latest_jpeg = jpeg
        self.fps = fps
        self.bus.emit("FRAME_READY", {"fps": fps, "source": "gesture"})

    def stop(self) -> None:
        """Dừng vòng lặp và đóng nguồn camera."""
        self.running = False
