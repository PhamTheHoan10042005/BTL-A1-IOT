from __future__ import annotations

import csv
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

REQUIRED_FIELDS = [
    "event_id",
    "event_type",
    "timestamp",
    "device_id",
    "temperature_c",
    "humidity_percent",
    "motion_detected",
]

NUMERIC_FIELDS = [
    "temperature_c",
    "humidity_percent",
    "light_lux",
    "co2_ppm",
    "smoke_ppm",
    "battery_percent",
]


@dataclass(frozen=True)
class DeviceInfo:
    device_id: str
    device_type: str
    location: str
    room: str
    status: str


class ProcessingError(Exception):
    def __init__(self, message: str, *, code: str, details: Optional[dict] = None) -> None:
        super().__init__(message)
        self.code = code
        self.details = details or {}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_device_registry(csv_path: str | Path) -> Dict[str, DeviceInfo]:
    path = Path(csv_path)
    if not path.exists():
        return {}
    devices: Dict[str, DeviceInfo] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            device_id = (row.get("device_id") or "").strip()
            if not device_id:
                continue
            devices[device_id] = DeviceInfo(
                device_id=device_id,
                device_type=(row.get("device_type") or "").strip(),
                location=(row.get("location") or "").strip(),
                room=(row.get("room") or "").strip(),
                status=(row.get("status") or "").strip() or "active",
            )
    return devices


def _parse_timestamp(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ProcessingError("timestamp is required and must be a string", code="invalid_timestamp")
    text = value.strip()
    # Accept ISO-8601 with Z or offset. Preserve original value if it parses.
    try:
        datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ProcessingError("timestamp must be ISO 8601", code="invalid_timestamp") from exc
    return text


def _as_number(value: Any, field: str) -> Optional[float]:
    if value is None:
        return None
    if isinstance(value, bool):
        raise ProcessingError(f"{field} must be numeric", code="invalid_numeric_field", details={"field": field})
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ProcessingError(f"{field} must be numeric", code="invalid_numeric_field", details={"field": field}) from exc


def _as_bool(value: Any, field: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"true", "1", "yes"}:
            return True
        if lowered in {"false", "0", "no"}:
            return False
    raise ProcessingError(f"{field} must be boolean", code="invalid_boolean_field", details={"field": field})


def validate_required_fields(raw: Dict[str, Any]) -> None:
    missing = [field for field in REQUIRED_FIELDS if field not in raw]
    if missing:
        raise ProcessingError(
            "missing required fields",
            code="missing_required_field",
            details={"missing_fields": missing},
        )


def normalize_raw_event(raw: Dict[str, Any]) -> Dict[str, Any]:
    validate_required_fields(raw)
    normalized: Dict[str, Any] = {
        "event_id": str(raw.get("event_id")),
        "event_type": str(raw.get("event_type")),
        "source_service": str(raw.get("source_service") or "pi-iot-simulator"),
        "device_id": str(raw.get("device_id")),
        "timestamp": _parse_timestamp(raw.get("timestamp")),
        "location": str(raw.get("location") or "Unknown Area"),
        "motion_detected": _as_bool(raw.get("motion_detected"), "motion_detected"),
    }
    for field in NUMERIC_FIELDS:
        normalized[field] = _as_number(raw.get(field), field)
    return normalized


def classify_event(normalized: Dict[str, Any], registry: Dict[str, DeviceInfo]) -> Tuple[str, str, str]:
    device_id = normalized["device_id"]
    if device_id not in registry:
        return "invalid_device", "high", "device_not_registered"

    temperature = normalized.get("temperature_c")
    humidity = normalized.get("humidity_percent")
    co2 = normalized.get("co2_ppm")
    smoke = normalized.get("smoke_ppm")
    battery = normalized.get("battery_percent")

    if temperature is None or humidity is None:
        return "sensor_error", "medium", "missing_sensor_value"

    if temperature >= 40:
        return "danger", "high", "temperature_too_high"
    if co2 is not None and co2 >= 1800:
        return "danger", "high", "co2_too_high"
    if smoke is not None and smoke >= 1.0:
        return "danger", "high", "smoke_detected"

    if temperature >= 35:
        return "warning", "medium", "temperature_warning"
    if humidity >= 85:
        return "warning", "medium", "humidity_too_high"
    if co2 is not None and co2 >= 1200:
        return "warning", "medium", "co2_warning"
    if smoke is not None and smoke >= 0.5:
        return "warning", "medium", "smoke_warning"
    if battery is not None and battery < 20:
        return "warning", "medium", "low_battery"

    return "normal", "none", "environment_normal"


def build_processed_event(raw: Dict[str, Any], registry: Dict[str, DeviceInfo], *, source_service: str = "team-iot") -> Dict[str, Any]:
    normalized = normalize_raw_event(raw)
    status, alert_level, reason = classify_event(normalized, registry)
    device_info = registry.get(normalized["device_id"])
    location = device_info.location if device_info else normalized.get("location", "Unknown Area")

    return {
        "event_id": f"sensor-event-{uuid.uuid4().hex[:12]}",
        "event_type": "sensor.reading.processed",
        "source_service": source_service,
        "timestamp": now_iso(),
        "raw_event_id": normalized["event_id"],
        "device_id": normalized["device_id"],
        "location": location,
        "temperature_c": normalized.get("temperature_c"),
        "humidity_percent": normalized.get("humidity_percent"),
        "motion_detected": normalized.get("motion_detected"),
        "light_lux": normalized.get("light_lux"),
        "co2_ppm": normalized.get("co2_ppm"),
        "smoke_ppm": normalized.get("smoke_ppm"),
        "battery_percent": normalized.get("battery_percent"),
        "status": status,
        "alert_level": alert_level,
        "reason": reason,
    }
