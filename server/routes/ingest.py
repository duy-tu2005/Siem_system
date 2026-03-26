"""
Ingest routes.
"""

from flask import Blueprint, jsonify, request

from services.ingest_service import ingest_events

bp = Blueprint("ingest", __name__)


@bp.route("/ingest", methods=["POST"])
def ingest():
    try:
        result = ingest_events(request.get_json())
        return jsonify(result), 200
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    except Exception as error:
        print(f"Error in /ingest: {error}")
        return jsonify({"error": str(error)}), 500
