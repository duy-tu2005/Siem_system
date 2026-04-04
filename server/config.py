"""
Configuration for the SIEM server.
"""

from pathlib import Path

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "siem.db"
HOST = "0.0.0.0"
PORT = 5000
DEBUG = False
DEFAULT_LOG_LIMIT = 500
MAX_INGEST_BATCH = 1000
ENABLE_SYSLOG_LISTENER = True
SYSLOG_HOST = "0.0.0.0"
SYSLOG_PORT = 5514
