"""Backward-compatible alias for LocalCameraSource."""
from .local_camera_source import (
    LocalCameraSource,
    format_local_camera_label,
    open_local_capture,
    probe_local_cameras,
)

WebcamCameraSource = LocalCameraSource

__all__ = [
    "WebcamCameraSource",
    "LocalCameraSource",
    "format_local_camera_label",
    "open_local_capture",
    "probe_local_cameras",
]
