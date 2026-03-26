"""
HTTP sender for SIEM events.
"""

from datetime import datetime

import requests


class EventSender:
    def __init__(self, ingest_endpoint: str, agent_id: str):
        self.ingest_endpoint = ingest_endpoint
        self.agent_id = agent_id

    def send(self, events):
        if not events:
            return True

        payload = {
            "host": {"name": self.agent_id},
            "source_type": "windows_eventlog",
            "events": events,
        }

        try:
            response = requests.post(self.ingest_endpoint, json=payload, timeout=10)
            if response.status_code == 200:
                print(f"[{datetime.now()}] Sent {len(events)} events to server")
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
