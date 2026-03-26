"""
Business logic for ingesting events.
"""

from datetime import datetime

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


def ingest_events(payload):
    data = validate_payload(payload)
    host_name = data.get("host", {}).get("name", "UNKNOWN")
    source_type = data.get("source_type", "unknown")
    events = [normalize_event(event) for event in data.get("events", [])]

    connection = get_db()
    cursor = connection.cursor()

    for event in events:
        cursor.execute(
            """
            INSERT INTO logs
            (host_name, source_type, timestamp, channel, event_id, level, provider, message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                host_name,
                source_type,
                event["timestamp"],
                event["channel"],
                event["event_id"],
                event["level"],
                event["provider"],
                event["message"],
            ),
        )

    connection.commit()
    connection.close()

    print(f"[{datetime.now()}] Ingested {len(events)} events from {host_name}")

    return {
        "status": "success",
        "events_processed": len(events),
        "host_name": host_name,
    }
