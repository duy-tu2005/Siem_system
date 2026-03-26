"""
Main loop for the SIEM agent.
"""

import sys
import time
from datetime import datetime

from collector import EventCollector
from config import AGENT_ID, BATCH_SIZE, CHANNELS, INGEST_ENDPOINT, POLL_INTERVAL, SERVER_URL, STATE_FILE
from sender import EventSender
from state import AgentState


class EventLogAgent:
    def __init__(self):
        self.state = AgentState(STATE_FILE)
        self.collector = EventCollector()
        self.sender = EventSender(INGEST_ENDPOINT, AGENT_ID)

    def run(self):
        print(f"Starting SIEM Agent (ID: {AGENT_ID})")
        print(f"Server: {SERVER_URL}")
        print(f"Polling interval: {POLL_INTERVAL}s")
        print("-" * 50)

        try:
            while True:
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

                if events:
                    if self.sender.send(events):
                        for channel, record_id in next_state.items():
                            self.state.set_last_record_id(channel, record_id)
                        self.state.save()
                else:
                    print(f"[{datetime.now()}] No new events")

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
