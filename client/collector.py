"""
Platform-aware log collectors.
"""

from datetime import datetime
import platform


LEVEL_MAP = {
    1: "Error",
    2: "Warning",
    3: "Information",
    4: "Information",
    5: "Verbose",
}


try:
    import win32evtlog
except ImportError:
    win32evtlog = None


class EventCollector:
    def __init__(self):
        self.platform_name = platform.system().lower()

    def is_supported(self) -> bool:
        return self.platform_name == "windows" and win32evtlog is not None

    def collect_events(self, channel: str, last_record_id: int, max_events: int):
        if not self.is_supported():
            return [], last_record_id

        events = []
        latest_record_id = last_record_id

        try:
            handle = win32evtlog.OpenEventLog(None, channel)
            flags = (
                win32evtlog.EVENTLOG_FORWARDS_READ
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
            "source": f"WinEventLog:{channel}",
            "sourcetype": "windows:eventlog",
            "channel": channel,
            "event_id": event.EventID,
            "level": LEVEL_MAP.get(event.EventType, "Information"),
            "provider": event.SourceName,
            "message": message[:500],
            "raw_event": message[:2000],
        }

    def _format_timestamp(self, value):
        try:
            if hasattr(value, "isoformat"):
                return value.isoformat() + "Z"
        except Exception:
            pass
        return datetime.now().isoformat() + "Z"
