"""
Shared data helpers for the SIEM server.
"""

import json
from datetime import datetime, timezone
from typing import Any


LOG_FIELDS = (
    "timestamp",
    "source",
    "sourcetype",
    "channel",
    "event_id",
    "level",
    "provider",
    "message",
    "raw_event",
    "event_data",
    "src_ip",
    "dst_ip",
    "src_port",
    "dst_port",
    "http_method",
    "url",
    "status_code",
    "action",
    "protocol",
)


def row_to_dict(row) -> dict[str, Any]:
    data = dict(row)
    if data.get("event_data"):
        try:
            data["event_data"] = json.loads(data["event_data"])
        except (TypeError, ValueError):
            pass
    return data


def _normalize_timestamp(value: Any) -> str:
    if isinstance(value, str) and value:
        return value
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return datetime.now(timezone.utc).isoformat()


def _normalize_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _normalize_json(value: Any) -> str | None:
    if value in (None, "", {}):
        return None
    if isinstance(value, str):
        return value
    try:
        return json.dumps(value, ensure_ascii=True)
    except (TypeError, ValueError):
        return json.dumps({"value": str(value)}, ensure_ascii=True)


def normalize_event(event: dict[str, Any]) -> dict[str, Any]:
    message = event.get("message")
    raw_event = event.get("raw_event")

    return {
        "timestamp": _normalize_timestamp(event.get("timestamp")),
        "source": event.get("source"),
        "sourcetype": event.get("sourcetype"),
        "channel": event.get("channel"),
        "event_id": _normalize_int(event.get("event_id")),
        "level": event.get("level") or "Information",
        "provider": event.get("provider"),
        "message": message or raw_event or "",
        "raw_event": raw_event or message or "",
        "event_data": _normalize_json(event.get("event_data")),
        "src_ip": event.get("src_ip"),
        "dst_ip": event.get("dst_ip"),
        "src_port": _normalize_int(event.get("src_port")),
        "dst_port": _normalize_int(event.get("dst_port")),
        "http_method": event.get("http_method"),
        "url": event.get("url"),
        "status_code": _normalize_int(event.get("status_code")),
        "action": event.get("action"),
        "protocol": event.get("protocol"),
    }
