"""
Database helpers for the SIEM server.
"""

import sqlite3

from config import DB_PATH


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            host_name TEXT NOT NULL,
            source_type TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            channel TEXT,
            event_id INTEGER,
            level TEXT,
            provider TEXT,
            message TEXT,
            received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_host ON logs(host_name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON logs(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_channel ON logs(channel)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_event_id ON logs(event_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_level ON logs(level)")

    connection.commit()
    connection.close()
