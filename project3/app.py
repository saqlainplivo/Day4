from flask import Flask, jsonify
from datetime import datetime
import redis
import json

app = Flask(__name__)
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

SESSION_TTL = 1800  # 30 minutes in seconds


@app.route("/start-session/<caller_id>", methods=["POST"])
def start_session(caller_id):
    session_data = {
        "caller_id": caller_id,
        "step": "greeting",
        "started_at": datetime.utcnow().isoformat(),
    }
    key = f"session:{caller_id}"
    r.setex(key, SESSION_TTL, json.dumps(session_data))
    return jsonify({"created": True, "session": session_data, "ttl": SESSION_TTL}), 201


@app.route("/get-session/<caller_id>", methods=["GET"])
def get_session(caller_id):
    key = f"session:{caller_id}"
    data = r.get(key)
    if not data:
        return jsonify({"error": "Session not found or expired"}), 404
    ttl = r.ttl(key)
    return jsonify({"session": json.loads(data), "ttl_remaining": ttl})


@app.route("/update-session/<caller_id>/<step>", methods=["PUT"])
def update_session(caller_id, step):
    key = f"session:{caller_id}"
    data = r.get(key)
    if not data:
        return jsonify({"error": "Session not found or expired"}), 404
    session_data = json.loads(data)
    session_data["step"] = step
    ttl = r.ttl(key)
    r.setex(key, ttl, json.dumps(session_data))
    return jsonify({"updated": True, "session": session_data, "ttl_remaining": ttl})


if __name__ == "__main__":
    app.run(port=5002)
