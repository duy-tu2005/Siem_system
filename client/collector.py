"""
Windows Event Log collection.
"""

from datetime import datetime
import sys

try:
    import win32evtlog
except ImportError:
    print("Error: win32evtlog not installed. Install with: pip install pywin32")
    sys.exit(1)


LEVEL_MAP = {
    1: "Error",
    2: "Warning",
    3: "Information",
    4: "Information",
    5: "Verbose",
}


class EventCollector:
    def collect_events(self, channel: str, last_record_id: int, max_events: int):
        events = []
        latest_record_id = last_record_id

        try:
            handle = win32evtlog.OpenEventLog(None, channel)
            flags = (
                win32evtlog.EVENTLOG_BACKWARDS_READ
                | win32evtlog.EVENTLOG_SEQUENTIAL_READ
            )

            while True:
                raw_events = win32evtlog.ReadEventLog(handle, flags, 0)
                if not raw_events:
                    break

                for event in raw_events:
                    record_id = event.RecordNumber
                    if record_id <= last_record_id:
                        continue

                    events.append(self._to_dict(event, channel))
                    latest_record_id = max(latest_record_id, record_id)

                    if len(events) >= max_events:
                        break

                if len(events) >= max_events:
                    break

            win32evtlog.CloseEventLog(handle)
        except Exception as error:
            print(f"Error collecting events from {channel}: {error}")

        return events, latest_record_id

    def _to_dict(self, event, channel: str):
        timestamp = self._format_timestamp(event.TimeGenerated)
        message = event.StringInserts[0] if event.StringInserts else "No message"

        return {
            "timestamp": timestamp,
            "channel": channel,
            "event_id": event.EventID,
            "level": LEVEL_MAP.get(event.EventType, "Information"),
            "provider": event.SourceName,
            "message": message[:500],
        }

    def _format_timestamp(self, value):
        try:
            if hasattr(value, "isoformat"):
                return value.isoformat() + "Z"
        except Exception:
            pass
        return datetime.now().isoformat() + "Z"
