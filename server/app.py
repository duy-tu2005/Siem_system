"""
Minimal SIEM Server - Receives and stores Windows Event Logs.
"""

from flask import Flask, redirect, url_for
from flask_cors import CORS

from config import DEBUG, HOST, PORT
from db import init_db
from routes.health import bp as health_bp
from routes.ingest import bp as ingest_bp
from routes.logs import bp as logs_bp
from routes.meta import bp as meta_bp
from syslog_listener import start_syslog_listener


def create_app():
    app = Flask(__name__, static_folder="static", static_url_path="/static")
    CORS(app)

    app.register_blueprint(ingest_bp)
    app.register_blueprint(logs_bp)
    app.register_blueprint(meta_bp)
    app.register_blueprint(health_bp)

    @app.route("/")
    def index():
        return redirect(url_for("static", filename="index.html"))

    @app.route("/index.html")
    def dashboard():
        return redirect(url_for("static", filename="index.html"))

    return app


app = create_app()


if __name__ == "__main__":
    init_db()
    start_syslog_listener()
    print(f"SIEM Server starting on http://localhost:{PORT}")
    app.run(host=HOST, port=PORT, debug=DEBUG)
