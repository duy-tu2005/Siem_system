"""
File-based collectors for web and application logs such as Apache.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path


APACHE_ACCESS_PATTERN = re.compile(
    r'(?P<src_ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+)\s+(?P<url>\S+)\s+(?P<protocol>[^"]+)" '
    r"(?P<status_code>\d{3}) (?P<bytes>\S+)"
)


def _to_iso8601(value: str) -> str:
    try:
        parsed = datetime.strptime(value, "%d/%b/%Y:%H:%M:%S %z")
        return parsed.astimezone(timezone.utc).isoformat()
    except ValueError:
        return datetime.now(timezone.utc).isoformat()


class ApacheLogCollector:
    def collect(self, path: str, offset: int, max_events: int, *, error_log: bool = False):
        file_path = Path(path)
        if not file_path.exists():
            return [], offset

        events = []
        next_offset = offset

        with open(file_path, "r", encoding="utf-8", errors="replace") as file:
            file.seek(offset)

            while len(events) < max_events:
                line = file.readline()
                if not line:
                    break

                next_offset = file.tell()
                line = line.strip()
                if not line:
                    continue

                event = (
                    self._parse_error_line(line, str(file_path))
                    if error_log
                    else self._parse_access_line(line, str(file_path))
                )
                events.append(event)

        return events, next_offset

    def _parse_access_line(self, line: str, source: str):
        match = APACHE_ACCESS_PATTERN.match(line)
        if not match:
            return {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "source": source,
                "sourcetype": "web:access",
                "provider": "apache",
                "message": line[:500],
                "raw_event": line[:2000],
            }

        protocol = match.group("protocol")
        return {
            "timestamp": _to_iso8601(match.group("timestamp")),
            "source": source,
            "sourcetype": "web:access",
            "provider": "apache",
            "message": line[:500],
            "raw_event": line[:2000],
            "src_ip": match.group("src_ip"),
            "http_method": match.group("method"),
            "url": match.group("url"),
            "status_code": match.group("status_code"),
            "protocol": protocol.replace("HTTP/", "") if protocol.startswith("HTTP/") else protocol,
            "event_data": {
                "bytes": match.group("bytes"),
            },
        }

    def _parse_error_line(self, line: str, source: str):
        lowered = line.lower()
        level = "Information"
        if "error" in lowered or "crit" in lowered:
            level = "Error"
        elif "warn" in lowered:
            level = "Warning"

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "sourcetype": "web:error",
            "provider": "apache",
            "level": level,
            "message": line[:500],
            "raw_event": line[:2000],
        }
