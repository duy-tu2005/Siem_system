"""
Log query routes.
"""

from flask import Blueprint, jsonify, request

from config import DEFAULT_LOG_LIMIT
from services.log_service import get_logs

bp = Blueprint("logs", __name__)


@bp.route("/logs", methods=["GET"])
def logs():
    try:
        filters = {
            "host": request.args.get("host"),
            "channel": request.args.get("channel"),
            "event_id": request.args.get("event_id", type=int),
            "level": request.args.get("level"),
            "keyword": request.args.get("keyword"),
            "start_time": request.args.get("start_time"),
            "end_time": request.args.get("end_time"),
            "limit": request.args.get("limit", DEFAULT_LOG_LIMIT, type=int),
            "offset": request.args.get("offset", 0, type=int),
        }
        return jsonify(get_logs(filters)), 200
    except Exception as error:
        print(f"Error in /logs: {error}")
        return jsonify({"error": str(error)}), 500
