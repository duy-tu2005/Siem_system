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

    if filters.get("source_type"):
        clauses.append("source_type = ?")
        params.append(filters["source_type"])

    if filters.get("source"):
        clauses.append("source = ?")
        params.append(filters["source"])

    if filters.get("sourcetype"):
        clauses.append("sourcetype = ?")
        params.append(filters["sourcetype"])

    if filters.get("channel"):
        clauses.append("channel = ?")
        params.append(filters["channel"])

    if filters.get("event_id") is not None:
        clauses.append("event_id = ?")
        params.append(filters["event_id"])

    if filters.get("level"):
        clauses.append("level = ?")
        params.append(filters["level"])

    if filters.get("src_ip"):
        clauses.append("src_ip = ?")
        params.append(filters["src_ip"])

    if filters.get("dst_ip"):
        clauses.append("dst_ip = ?")
        params.append(filters["dst_ip"])

    if filters.get("status_code") is not None:
        clauses.append("status_code = ?")
        params.append(filters["status_code"])

    if filters.get("action"):
        clauses.append("action = ?")
        params.append(filters["action"])

    if filters.get("keyword"):
        clauses.append(
            "(message LIKE ? OR provider LIKE ? OR raw_event LIKE ? OR url LIKE ? OR source LIKE ?)"
        )
        keyword = f"%{filters['keyword']}%"
        params.extend([keyword, keyword, keyword, keyword, keyword])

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
        ORDER BY timestamp DESC, id DESC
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


def _get_distinct(field, *, host=None, source_type=None):
    connection = get_db()
    cursor = connection.cursor()

    clauses = [f"{field} IS NOT NULL", f"{field} != ''"]
    params = []

    if host:
        clauses.append("host_name = ?")
        params.append(host)

    if source_type:
        clauses.append("source_type = ?")
        params.append(source_type)

    where_sql = " AND ".join(clauses)
    cursor.execute(
        f"SELECT DISTINCT {field} FROM logs WHERE {where_sql} ORDER BY {field}",
        params,
    )
    values = [row[0] for row in cursor.fetchall()]
    connection.close()
    return values


def get_hosts():
    return {"hosts": _get_distinct("host_name")}


def get_channels(host=None, source_type=None):
    return {"channels": _get_distinct("channel", host=host, source_type=source_type)}


def get_source_types():
    return {"source_types": _get_distinct("source_type")}


def get_sources(host=None, source_type=None):
    return {"sources": _get_distinct("source", host=host, source_type=source_type)}


def get_sourcetypes(source_type=None):
    return {"sourcetypes": _get_distinct("sourcetype", source_type=source_type)}


def get_stats():
    connection = get_db()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM logs")
    total_logs = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT host_name) FROM logs")
    total_hosts = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT channel) FROM logs WHERE channel IS NOT NULL")
    total_channels = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT source_type) FROM logs")
    total_source_types = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT source) FROM logs WHERE source IS NOT NULL")
    total_sources = cursor.fetchone()[0]

    cursor.execute("SELECT level, COUNT(*) FROM logs GROUP BY level")
    by_level = {row[0] or "Unknown": row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT source_type, COUNT(*) FROM logs GROUP BY source_type")
    by_source_type = {row[0] or "unknown": row[1] for row in cursor.fetchall()}

    connection.close()

    return {
        "total_logs": total_logs,
        "total_hosts": total_hosts,
        "total_channels": total_channels,
        "total_source_types": total_source_types,
        "total_sources": total_sources,
        "by_level": by_level,
        "by_source_type": by_source_type,
    }
