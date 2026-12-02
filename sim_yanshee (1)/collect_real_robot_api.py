"""Collect real YanShee HTTP API behavior for simulator import.

The collector records request shape, response shape, timing, and discovered
action names without requiring the OpenADK package.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional
from urllib.parse import urljoin

import sys

import requests


DEFAULT_BASE_URL = os.getenv("YANSHEE_BASE_URL", "http://192.168.137.234:9090/")
DEFAULT_TIMEOUT = float(os.getenv("YANSHEE_TIMEOUT", "8"))


@dataclass
class EndpointProbe:
    method: str
    path: str
    label: str
    json_body: Optional[Dict[str, Any]] = None
    params: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, str]] = None
    safe: bool = True


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize_base_url(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("base URL/host must not be empty")
    if not value.startswith(("http://", "https://")):
        value = "http://" + value
    # If the user supplied the /v1 suffix, strip it so we can append probe paths starting with /v1
    val_lower = value.rstrip("/").lower()
    if val_lower.endswith("/v1"):
        value = value.rstrip("/")[:-2]
    return value.rstrip("/") + "/"


def parse_json_response(resp: requests.Response) -> Any:
    try:
        return resp.json()
    except ValueError:
        return {"raw_text": resp.text[:5000]}


def call_endpoint(session: requests.Session, base_url: str, probe: EndpointProbe, timeout: float) -> Dict[str, Any]:
    url = urljoin(base_url, probe.path.lstrip("/"))
    headers = dict(probe.headers or {})
    started = time.perf_counter()
    wall_started = utc_now()

    record: Dict[str, Any] = {
        "label": probe.label,
        "request": {
            "method": probe.method.upper(),
            "url": url,
            "path": probe.path,
            "headers": headers,
            "params": probe.params or {},
            "json": probe.json_body,
        },
        "timing": {"started_at": wall_started},
        "response": None,
        "error": None,
    }
    try:
        resp = session.request(
            probe.method.upper(),
            url,
            headers=headers,
            params=probe.params,
            json=probe.json_body,
            timeout=timeout,
        )
        elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
        record["timing"].update({"elapsed_ms": elapsed_ms, "ended_at": utc_now()})
        record["response"] = {
            "status_code": resp.status_code,
            "headers": dict(resp.headers),
            "body": parse_json_response(resp),
        }
    except requests.RequestException as exc:
        elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
        record["timing"].update({"elapsed_ms": elapsed_ms, "ended_at": utc_now()})
        record["error"] = {"type": exc.__class__.__name__, "message": str(exc)}
    return record


def extract_action_names(value: Any) -> List[str]:
    """Best-effort extraction from common YanShee/OpenADK response shapes."""
    names: List[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for key in ("name", "motion_name", "action_name"):
                item = node.get(key)
                if isinstance(item, str) and item.strip():
                    names.append(item.strip())
            for item in node.values():
                walk(item)
        elif isinstance(node, list):
            for item in node:
                if isinstance(item, str) and item.strip():
                    names.append(item.strip())
                else:
                    walk(item)

    walk(value)
    return sorted(set(names))


def default_probes(session_id: str) -> List[EndpointProbe]:
    headers = {"X-Session-ID": session_id}
    return [
        EndpointProbe("GET", "/v1/system/version", "system.version", headers=headers),
        EndpointProbe("GET", "/v1/devices/versions", "devices.versions", params={"type": "core"}, headers=headers),
        EndpointProbe("GET", "/v1/devices/battery", "devices.battery", headers=headers),
        EndpointProbe("GET", "/v1/devices/volume", "devices.volume.get", headers=headers),
        EndpointProbe("PUT", "/v1/devices/volume", "devices.volume.put", {"volume": 50}, headers=headers),
        EndpointProbe("GET", "/v1/motions", "motions.status", headers=headers),
        EndpointProbe("GET", "/v1/motions/list", "motions.list", headers=headers),
        EndpointProbe("PUT", "/v1/motions", "motions.stop", {"operation": "stop"}, headers=headers),
        EndpointProbe("POST", "/v1/robots/led", "robots.led.post", {"r": 0, "g": 0, "b": 32}, headers=headers),
        EndpointProbe("PUT", "/v1/robots/led", "robots.led.put", {"r": 0, "g": 0, "b": 32}, headers=headers),
        EndpointProbe("POST", "/v1/robots/tts/play", "tts.play.post", {"text": "API collection test"}, headers=headers),
        EndpointProbe("GET", "/v1/robots/tts/play", "tts.play.status", headers=headers),
        EndpointProbe("DELETE", "/v1/robots/tts/play", "tts.play.delete", headers=headers),
        EndpointProbe("GET", "/v1/robots/sensors", "robots.sensors", headers=headers),
        EndpointProbe("POST", "/v1/vision/face/detect", "vision.face.detect", {"timeout": 1}, headers=headers),
        EndpointProbe("GET", "/v1/vision/face/detect", "vision.face.last", headers=headers),
        EndpointProbe("POST", "/v1/vision/gesture/detect", "vision.gesture.detect", {"timeout": 1}, headers=headers),
        EndpointProbe("GET", "/v1/vision/gesture/detect", "vision.gesture.last", headers=headers),
        EndpointProbe("POST", "/v1/voice/recognition", "voice.recognition.post", {"timeout": 1}, headers=headers),
        EndpointProbe("GET", "/v1/voice/recognition", "voice.recognition.last", headers=headers),
        EndpointProbe("PUT", "/v1/media/music", "media.music.start", {"operation": "start", "name": "happy"}, headers=headers),
        EndpointProbe("PUT", "/v1/media/music", "media.music.stop", {"operation": "stop"}, headers=headers),
    ]


def motion_probes(action_names: Iterable[str], session_id: str, limit: int) -> List[EndpointProbe]:
    headers = {"X-Session-ID": session_id}
    probes: List[EndpointProbe] = []
    for name in list(action_names)[:limit]:
        probes.append(EndpointProbe("PUT", "/v1/motions", f"motion.start.{name}", {
            "operation": "start",
            "motion": {"name": name, "speed": "normal", "repeat": 1},
        }, headers=headers, safe=False))
        probes.append(EndpointProbe("PUT", "/v1/motions", f"motion.stop.{name}", {"operation": "stop"}, headers=headers))
    return probes


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect real YanShee REST API data as JSON.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Robot base URL, e.g. http://192.168.137.234/")
    parser.add_argument("--out", default="data/real_robot", help="Output directory under sim_yanshee")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="HTTP timeout seconds")
    parser.add_argument("--session-id", default="collector-" + uuid.uuid4().hex[:8], help="X-Session-ID value")
    parser.add_argument("--motion-limit", type=int, default=20, help="Max discovered motions to start/stop")
    parser.add_argument("--skip-actions", action="store_true", help="Do not start/stop discovered motions")
    args = parser.parse_args()

    base_url = normalize_base_url(args.base_url)
    out_dir = Path(__file__).resolve().parent / args.out
    session = requests.Session()
    results: List[Dict[str, Any]] = []
    actions: List[str] = []

    for probe in default_probes(args.session_id):
        record = call_endpoint(session, base_url, probe, args.timeout)
        results.append(record)
        if probe.label == "motions.list" and record.get("response"):
            actions = extract_action_names(record["response"].get("body"))

    if actions and not args.skip_actions:
        for probe in motion_probes(actions, args.session_id, args.motion_limit):
            results.append(call_endpoint(session, base_url, probe, args.timeout))
            time.sleep(0.2)

    bundle = {
        "schema_version": 1,
        "collected_at": utc_now(),
        "robot_base_url": base_url,
        "session_id": args.session_id,
        "action_names": actions,
        "endpoints": results,
    }
    write_json(out_dir / "api_capture.json", bundle)
    write_json(out_dir / "action_names.json", {"action_names": actions, "count": len(actions)})
    
    def safe_print_path(prefix: str, path: Path) -> None:
        try:
            rel_path = path.relative_to(Path.cwd())
            print(f"{prefix} {rel_path}")
        except ValueError:
            encoding = sys.stdout.encoding or "utf-8"
            safe_str = str(path).encode(encoding, errors="replace").decode(encoding)
            print(f"{prefix} {safe_str}")

    safe_print_path("Wrote", out_dir / "api_capture.json")
    safe_print_path("Wrote", out_dir / "action_names.json")
    print(f"Discovered {len(actions)} actions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())