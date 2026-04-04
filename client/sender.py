"""
HTTP sender for SIEM events.
"""

from datetime import datetime

import requests


class EventSender:
    def __init__(self, ingest_endpoint: str, agent_id: str):
        self.ingest_endpoint = ingest_endpoint
        self.agent_id = agent_id

    def send(
        self,
        events,
        *,
        source_type="windows_eventlog",
        source=None,
        sourcetype=None,
        host_name=None,
    ):
        if not events:
            return True

        payload = {
            "host": {"name": host_name or self.agent_id},
            "source_type": source_type,
            "events": events,
        }
        if source:
            payload["source"] = source
        if sourcetype:
            payload["sourcetype"] = sourcetype

        try:
            response = requests.post(self.ingest_endpoint, json=payload, timeout=10)
            if response.status_code == 200:
                print(
                    f"[{datetime.now()}] Sent {len(events)} events to server "
                    f"(source_type={source_type})"
                )
                return True

            print(
                f"[{datetime.now()}] Server error: "
                f"{response.status_code} - {response.text}"
            )
            return False
        except requests.exceptions.ConnectionError:
            print(
                f"[{datetime.now()}] Connection error: "
                f"Cannot reach server at {self.ingest_endpoint}"
            )
            return False
        except Exception as error:
            print(f"[{datetime.now()}] Error sending to server: {error}")
            return False
