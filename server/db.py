"""
Database helpers for the SIEM server.
"""

import sqlite3

from config import DB_PATH


LOG_COLUMNS = {
    "host_name": "TEXT NOT NULL",
    "source_type": "TEXT NOT NULL",
    "source": "TEXT",
    "sourcetype": "TEXT",
    "timestamp": "TEXT NOT NULL",
    "channel": "TEXT",
    "event_id": "INTEGER",
    "level": "TEXT",
    "provider": "TEXT",
    "message": "TEXT",
    "raw_event": "TEXT",
    "event_data": "TEXT",
    "src_ip": "TEXT",
    "dst_ip": "TEXT",
    "src_port": "INTEGER",
    "dst_port": "INTEGER",
    "http_method": "TEXT",
    "url": "TEXT",
    "status_code": "INTEGER",
    "action": "TEXT",
    "protocol": "TEXT",
}


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _ensure_log_columns(cursor):
    cursor.execute("PRAGMA table_info(logs)")
    existing_columns = {row[1] for row in cursor.fetchall()}

    for column, definition in LOG_COLUMNS.items():
        if column not in existing_columns:
            cursor.execute(f"ALTER TABLE logs ADD COLUMN {column} {definition}")


def init_db():
    connection = get_db()
    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            host_name TEXT NOT NULL,
            source_type TEXT NOT NULL,
            source TEXT,
            sourcetype TEXT,
            timestamp TEXT NOT NULL,
            channel TEXT,
            event_id INTEGER,
            level TEXT,
            provider TEXT,
            message TEXT,
            raw_event TEXT,
            event_data TEXT,
            src_ip TEXT,
            dst_ip TEXT,
            src_port INTEGER,
            dst_port INTEGER,
            http_method TEXT,
            url TEXT,
            status_code INTEGER,
            action TEXT,
            protocol TEXT,
            received_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    _ensure_log_columns(cursor)
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_host ON logs(host_name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON logs(timestamp)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_channel ON logs(channel)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_event_id ON logs(event_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_level ON logs(level)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_source_type ON logs(source_type)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_source ON logs(source)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sourcetype ON logs(sourcetype)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_src_ip ON logs(src_ip)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_dst_ip ON logs(dst_ip)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_status_code ON logs(status_code)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_action ON logs(action)")

    connection.commit()
    connection.close()
