"""
Metadata routes.
"""

from flask import Blueprint, jsonify, request

from services.log_service import get_channels, get_hosts, get_stats

bp = Blueprint("meta", __name__)


@bp.route("/hosts", methods=["GET"])
def hosts():
    try:
        return jsonify(get_hosts()), 200
    except Exception as error:
        return jsonify({"error": str(error)}), 500


@bp.route("/channels", methods=["GET"])
def channels():
    try:
        return jsonify(get_channels(request.args.get("host"))), 200
    except Exception as error:
        return jsonify({"error": str(error)}), 500


@bp.route("/stats", methods=["GET"])
def stats():
    try:
        return jsonify(get_stats()), 200
    except Exception as error:
        return jsonify({"error": str(error)}), 500
