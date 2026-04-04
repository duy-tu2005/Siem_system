"""
Main loop for the SIEM agent.
"""

import sys
import time
from datetime import datetime

from collector import EventCollector
from config import (
    AGENT_ID,
    APACHE_ACCESS_LOGS,
    APACHE_ERROR_LOGS,
    BATCH_SIZE,
    CHANNELS,
    INGEST_ENDPOINT,
    POLL_INTERVAL,
    SERVER_URL,
    STATE_FILE,
)
from file_collectors import ApacheLogCollector
from sender import EventSender
from state import AgentState


class EventLogAgent:
    def __init__(self):
        self.state = AgentState(STATE_FILE)
        self.collector = EventCollector()
        self.apache_collector = ApacheLogCollector()
        self.sender = EventSender(INGEST_ENDPOINT, AGENT_ID)
        self.windows_supported = self.collector.is_supported()

    def _send_windows_events(self):
        if not self.windows_supported:
            return True, False

        events = []
        next_state = {}

        for channel in CHANNELS:
            last_record_id = self.state.get_last_record_id(channel)
            channel_events, latest_record_id = self.collector.collect_events(
                channel=channel,
                last_record_id=last_record_id,
                max_events=BATCH_SIZE,
            )
            events.extend(channel_events)
            next_state[channel] = latest_record_id

        if events and self.sender.send(
            events,
            source_type="windows_eventlog",
            sourcetype="windows:eventlog",
        ):
            for channel, record_id in next_state.items():
                self.state.set_last_record_id(channel, record_id)
            return True, True

        return (not events), bool(events)

    def _send_apache_logs(self, paths, *, error_log: bool):
        if not paths:
            return True, False

        state_prefix = "apache_error" if error_log else "apache_access"
        source_type = "web_log"
        sourcetype = "web:error" if error_log else "web:access"
        sent_any = False

        for path in paths:
            file_key = f"{state_prefix}:{path}"
            offset = self.state.get_file_offset(file_key)
            events, next_offset = self.apache_collector.collect(
                path,
                offset,
                BATCH_SIZE,
                error_log=error_log,
            )

            if not events:
                continue

            sent_any = True
            if self.sender.send(
                events,
                source_type=source_type,
                source=path,
                sourcetype=sourcetype,
            ):
                self.state.set_file_offset(file_key, next_offset)
            else:
                return False, sent_any

        return True, sent_any

    def run(self):
        print(f"Starting SIEM Agent (ID: {AGENT_ID})")
        print(f"Server: {SERVER_URL}")
        print(f"Polling interval: {POLL_INTERVAL}s")
        if self.windows_supported:
            print("Windows Event Log collector: enabled")
        else:
            print("Windows Event Log collector: disabled on this platform")
        print("-" * 50)

        try:
            while True:
                windows_ok, windows_sent = self._send_windows_events()
                access_ok, access_sent = self._send_apache_logs(
                    APACHE_ACCESS_LOGS,
                    error_log=False,
                )
                error_ok, error_sent = self._send_apache_logs(
                    APACHE_ERROR_LOGS,
                    error_log=True,
                )
                any_sent = windows_sent or access_sent or error_sent

                if windows_ok and access_ok and error_ok:
                    self.state.save()
                    if not any_sent:
                        print(f"[{datetime.now()}] No new events")
                else:
                    print(f"[{datetime.now()}] Some sources failed to send")

                time.sleep(POLL_INTERVAL)
        except KeyboardInterrupt:
            print("\nAgent stopped by user")
        except Exception as error:
            print(f"Fatal error: {error}")
            sys.exit(1)


def main():
    EventLogAgent().run()


if __name__ == "__main__":
    main()
