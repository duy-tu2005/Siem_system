"""
Shared data helpers for the SIEM server.
"""

from typing import Any


LOG_FIELDS = (
    "timestamp",
    "channel",
    "event_id",
    "level",
    "provider",
    "message",
)


def row_to_dict(row) -> dict[str, Any]:
    return dict(row)


def normalize_event(event: dict[str, Any]) -> dict[str, Any]:
    return {
        "timestamp": event.get("timestamp"),
        "channel": event.get("channel"),
        "event_id": event.get("event_id"),
        "level": event.get("level"),
        "provider": event.get("provider"),
        "message": event.get("message"),
    }
