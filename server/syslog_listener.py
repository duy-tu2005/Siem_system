"""
UDP syslog listener for firewall/network/web devices that can forward syslog.
"""

from __future__ import annotations

import re
import socketserver
import threading
from datetime import datetime, timezone

from config import ENABLE_SYSLOG_LISTENER, SYSLOG_HOST, SYSLOG_PORT
from services.ingest_service import store_events


SYSLOG_PATTERN = re.compile(
    r"^(?:<(?P<priority>\d+)>)?"
    r"(?:(?P<timestamp>[A-Z][a-z]{2}\s+\d+\s+\d{2}:\d{2}:\d{2})\s+)?"
    r"(?:(?P<host>\S+)\s+)?"
    r"(?:(?P<program>[\w./:-]+)(?:\[(?P<pid>\d+)\])?:\s+)?"
    r"(?P<message>.*)$"
)

IP_PORT_PATTERN = re.compile(r"(?P<ip>\d+\.\d+\.\d+\.\d+)(?::(?P<port>\d+))?")
HTTP_PATTERN = re.compile(
    r'"(?P<method>GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\s+(?P<url>\S+)(?:\s+HTTP/(?P<version>\d\.\d))?"\s+(?P<status>\d{3})'
)


def _parse_timestamp(value: str | None) -> str:
    if not value:
        return datetime.now(timezone.utc).isoformat()
    try:
        parsed = datetime.strptime(value, "%b %d %H:%M:%S")
        parsed = parsed.replace(year=datetime.now().year, tzinfo=timezone.utc)
        return parsed.isoformat()
    except ValueError:
        return datetime.now(timezone.utc).isoformat()


def parse_syslog_message(raw_message: str, remote_host: str):
    match = SYSLOG_PATTERN.match(raw_message.strip())
    if not match:
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "provider": "syslog",
            "message": raw_message.strip(),
            "raw_event": raw_message.strip(),
            "src_ip": remote_host,
            "event_data": {},
        }

    message = match.group("message").strip()
    program = match.group("program") or "syslog"
    host_name = match.group("host") or remote_host
    priority = match.group("priority")

    ip_matches = list(IP_PORT_PATTERN.finditer(message))
    src_ip = ip_matches[0].group("ip") if ip_matches else remote_host
    src_port = ip_matches[0].group("port") if ip_matches and ip_matches[0].group("port") else None
    dst_ip = ip_matches[1].group("ip") if len(ip_matches) > 1 else None
    dst_port = ip_matches[1].group("port") if len(ip_matches) > 1 and ip_matches[1].group("port") else None

    action = None
    upper_message = message.upper()
    for candidate in ("ALLOW", "ACCEPT", "PERMIT", "DENY", "DROP", "BLOCK"):
        if candidate in upper_message:
            action = candidate.lower()
            break

    protocol = None
    for candidate in ("TCP", "UDP", "ICMP", "HTTP", "HTTPS"):
        if candidate in upper_message:
            protocol = candidate
            break

    http_match = HTTP_PATTERN.search(message)
    event = {
        "timestamp": _parse_timestamp(match.group("timestamp")),
        "source": f"syslog://{host_name}/{program}",
        "sourcetype": "syslog",
        "provider": program,
        "message": message,
        "raw_event": raw_message.strip(),
        "src_ip": src_ip,
        "dst_ip": dst_ip,
        "src_port": src_port,
        "dst_port": dst_port,
        "action": action,
        "protocol": protocol,
        "event_data": {
            "priority": priority,
            "program": program,
            "pid": match.group("pid"),
            "remote_host": remote_host,
        },
    }

    if http_match:
        event["sourcetype"] = "web:access"
        event["http_method"] = http_match.group("method")
        event["url"] = http_match.group("url")
        event["status_code"] = http_match.group("status")
        if not event["protocol"]:
            event["protocol"] = "HTTP"
    elif any(token in upper_message for token in ("FIREWALL", "ASA", "TRAFFIC", "UTM")):
        event["sourcetype"] = "firewall:syslog"

    return event


class _SyslogHandler(socketserver.BaseRequestHandler):
    def handle(self):
        payload = self.request[0].decode("utf-8", errors="replace")
        remote_host = self.client_address[0]
        event = parse_syslog_message(payload, remote_host)

        store_events(
            {
                "host": {"name": remote_host},
                "source_type": "network_log",
                "source": event.get("source"),
                "sourcetype": event.get("sourcetype"),
                "events": [event],
            },
            default_host=remote_host,
            default_source_type="network_log",
            default_source=f"syslog://{remote_host}",
            default_sourcetype="syslog",
        )


_server = None
_thread = None


def start_syslog_listener():
    global _server, _thread

    if not ENABLE_SYSLOG_LISTENER or _server is not None:
        return

    class ThreadedUDPServer(socketserver.ThreadingUDPServer):
        allow_reuse_address = True

    _server = ThreadedUDPServer((SYSLOG_HOST, SYSLOG_PORT), _SyslogHandler)
    _thread = threading.Thread(target=_server.serve_forever, daemon=True)
    _thread.start()
    print(f"Syslog listener started on udp://{SYSLOG_HOST}:{SYSLOG_PORT}")
