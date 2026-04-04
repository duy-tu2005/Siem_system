"""
Business logic for ingesting events.
"""

from datetime import datetime
from typing import Any

from config import MAX_INGEST_BATCH
from db import get_db
from models import normalize_event


def validate_payload(payload):
    if not payload or "events" not in payload:
        raise ValueError("Invalid payload")

    events = payload.get("events", [])
    if not isinstance(events, list):
        raise ValueError("Events must be a list")
    if len(events) > MAX_INGEST_BATCH:
        raise ValueError(f"Too many events in one request. Max is {MAX_INGEST_BATCH}")

    return payload


def _prepare_events(
    payload: dict[str, Any],
    *,
    default_host: str | None = None,
    default_source_type: str | None = None,
    default_source: str | None = None,
    default_sourcetype: str | None = None,
):
    host_name = payload.get("host", {}).get("name") or default_host or "UNKNOWN"
    source_type = payload.get("source_type") or default_source_type or "generic_log"
    source = payload.get("source") or default_source
    sourcetype = payload.get("sourcetype") or default_sourcetype or source_type

    events = []
    for event in payload.get("events", []):
        normalized = normalize_event(event)
        normalized["source"] = normalized.get("source") or source
        normalized["sourcetype"] = normalized.get("sourcetype") or sourcetype
        events.append(normalized)

    return host_name, source_type, events


def store_events(
    payload: dict[str, Any],
    *,
    default_host: str | None = None,
    default_source_type: str | None = None,
    default_source: str | None = None,
    default_sourcetype: str | None = None,
):
    data = validate_payload(payload)
    host_name, source_type, events = _prepare_events(
        data,
        default_host=default_host,
        default_source_type=default_source_type,
        default_source=default_source,
        default_sourcetype=default_sourcetype,
    )

    connection = get_db()
    cursor = connection.cursor()

    for event in events:
        cursor.execute(
            """
            INSERT INTO logs (
                host_name, source_type, source, sourcetype, timestamp, channel,
                event_id, level, provider, message, raw_event, event_data,
                src_ip, dst_ip, src_port, dst_port, http_method, url,
                status_code, action, protocol
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                host_name,
                source_type,
                event["source"],
                event["sourcetype"],
                event["timestamp"],
                event["channel"],
                event["event_id"],
                event["level"],
                event["provider"],
                event["message"],
                event["raw_event"],
                event["event_data"],
                event["src_ip"],
                event["dst_ip"],
                event["src_port"],
                event["dst_port"],
                event["http_method"],
                event["url"],
                event["status_code"],
                event["action"],
                event["protocol"],
            ),
        )

    connection.commit()
    connection.close()

    print(
        f"[{datetime.now()}] Ingested {len(events)} events from {host_name} "
        f"(source_type={source_type})"
    )

    return host_name, source_type, events


def ingest_events(payload):
    host_name, source_type, events = store_events(payload)
    return {
        "status": "success",
        "events_processed": len(events),
        "host_name": host_name,
        "source_type": source_type,
    }
