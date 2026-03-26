"""
Business logic for querying log data.
"""

from config import DEFAULT_LOG_LIMIT
from db import get_db
from models import row_to_dict


def _build_filters(filters):
    clauses = []
    params = []

    if filters.get("host"):
        clauses.append("host_name = ?")
        params.append(filters["host"])

    if filters.get("channel"):
        clauses.append("channel = ?")
        params.append(filters["channel"])

    if filters.get("event_id") is not None:
        clauses.append("event_id = ?")
        params.append(filters["event_id"])

    if filters.get("level"):
        clauses.append("level = ?")
        params.append(filters["level"])

    if filters.get("keyword"):
        clauses.append("(message LIKE ? OR provider LIKE ?)")
        keyword = f"%{filters['keyword']}%"
        params.extend([keyword, keyword])

    if filters.get("start_time"):
        clauses.append("timestamp >= ?")
        params.append(filters["start_time"])

    if filters.get("end_time"):
        clauses.append("timestamp <= ?")
        params.append(filters["end_time"])

    where_sql = " AND ".join(clauses) if clauses else "1=1"
    return where_sql, params


def get_logs(filters):
    where_sql, params = _build_filters(filters)
    limit = filters.get("limit", DEFAULT_LOG_LIMIT)
    offset = filters.get("offset", 0)

    connection = get_db()
    cursor = connection.cursor()

    cursor.execute(
        f"""
        SELECT * FROM logs
        WHERE {where_sql}
        ORDER BY timestamp DESC
        LIMIT ? OFFSET ?
        """,
        [*params, limit, offset],
    )
    logs = [row_to_dict(row) for row in cursor.fetchall()]

    cursor.execute(
        f"""
        SELECT COUNT(*) FROM logs
        WHERE {where_sql}
        """,
        params,
    )
    total = cursor.fetchone()[0]
    connection.close()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "logs": logs,
    }


def get_hosts():
    connection = get_db()
    cursor = connection.cursor()
    cursor.execute("SELECT DISTINCT host_name FROM logs ORDER BY host_name")
    hosts = [row[0] for row in cursor.fetchall()]
    connection.close()
    return {"hosts": hosts}


def get_channels(host=None):
    connection = get_db()
    cursor = connection.cursor()

    if host:
        cursor.execute(
            "SELECT DISTINCT channel FROM logs WHERE host_name = ? ORDER BY channel",
            (host,),
        )
    else:
        cursor.execute("SELECT DISTINCT channel FROM logs ORDER BY channel")

    channels = [row[0] for row in cursor.fetchall() if row[0]]
    connection.close()
    return {"channels": channels}


def get_stats():
    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM logs")
    total_logs = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT host_name) FROM logs")
    total_hosts = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT channel) FROM logs")
    total_channels = cursor.fetchone()[0]

    cursor.execute("SELECT level, COUNT(*) FROM logs GROUP BY level")
    by_level = {row[0]: row[1] for row in cursor.fetchall()}

    connection.close()

    return {
        "total_logs": total_logs,
        "total_hosts": total_hosts,
        "total_channels": total_channels,
        "by_level": by_level,
    }
