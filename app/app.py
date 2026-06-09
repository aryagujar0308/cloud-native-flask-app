from flask import Flask, jsonify, render_template
import socket
import datetime
import os
import platform

app = Flask(__name__)

APP_NAME = "CloudDash"
APP_VERSION = "1.0.0"
ENVIRONMENT = os.environ.get("APP_ENV", "Production")


def get_system_info():
    return {
        "hostname": socket.gethostname(),
        "ip_address": socket.gethostbyname(socket.gethostname()),
        "os": platform.system(),
        "python_version": platform.python_version(),
        "server_time": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
        "uptime_since": os.environ.get("APP_START_TIME", datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")),
    }


@app.route("/")
def index():
    info = get_system_info()
    return render_template("index.html",
                           app_name=APP_NAME,
                           app_version=APP_VERSION,
                           environment=ENVIRONMENT,
                           **info)


@app.route("/health")
def health():
    info = get_system_info()
    return jsonify({
        "status": "healthy",
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": ENVIRONMENT,
        "hostname": info["hostname"],
        "server_time": info["server_time"],
        "checks": {
            "flask": "ok",
            "docker": "ok",
            "network": "ok"
        }
    }), 200


@app.route("/info")
def app_info():
    info = get_system_info()
    return jsonify({
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": ENVIRONMENT,
        "system": info
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
