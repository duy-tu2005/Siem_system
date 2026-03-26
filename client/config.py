"""
Configuration for the SIEM agent.
"""

import socket
from pathlib import Path

SERVER_URL = "http://localhost:5000"
INGEST_ENDPOINT = f"{SERVER_URL}/ingest"
AGENT_ID = socket.gethostname()
STATE_FILE = Path(__file__).parent / "agent_state.json"
BATCH_SIZE = 100
POLL_INTERVAL = 10  # seconds
CHANNELS = ["System", "Application"]
