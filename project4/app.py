from flask import Flask, request, jsonify, Response
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import redis
import json
from plivo import plivoxml
import logging

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql://saqlain.p@localhost:5432/project4_ivr"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
logging.basicConfig(level=logging.INFO)

db = SQLAlchemy(app)
r = redis.Redis(host="localhost", port=6379, decode_responses=True)

SESSION_TTL = 1800  # 30 minutes


# ── PostgreSQL Model ──

class CallLog(db.Model):
    __tablename__ = "call_logs"

    id = db.Column(db.Integer, primary_key=True)
    call_uuid = db.Column(db.String(100), unique=True, nullable=False)
    caller_number = db.Column(db.String(20), nullable=False)
    called_number = db.Column(db.String(20), nullable=False)
    call_status = db.Column(db.String(30), default="in_progress")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ── Helper: XML response ──

def xml_response(xml_body):
    return Response(xml_body, content_type="application/xml")


# ── Route: /answer ──

@app.route("/answer", methods=["GET", "POST"])
def answer():
    caller = request.values.get("From", "unknown")
    called = request.values.get("To", "unknown")
    call_uuid = request.values.get("CallUUID", "unknown")

    app.logger.info("Incoming call: %s -> %s (UUID: %s)", caller, called, call_uuid)

    # Store session in Redis
    try:
        session_data = {
            "caller_number": caller,
            "called_number": called,
            "call_uuid": call_uuid,
            "step": "main_menu",
            "started_at": datetime.utcnow().isoformat(),
        }
        r.setex(f"call:{call_uuid}", SESSION_TTL, json.dumps(session_data))
    except redis.ConnectionError:
        app.logger.error("Redis unavailable — continuing without session cache")

    # Log call in PostgreSQL
    try:
        log = CallLog(call_uuid=call_uuid, caller_number=caller, called_number=called)
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        app.logger.error("DB error logging call: %s", e)

    # Return IVR menu XML
    response = plivoxml.ResponseElement()
    get_digits = plivoxml.GetDigitsElement(
        action="/handle-input",
        method="POST",
        timeout=10,
        num_digits=1,
        retries=1,
    )
    get_digits.add(plivoxml.SpeakElement(
        "Welcome to Acme Corp. Press 1 for Sales. Press 2 for Support. Press 3 to hear your caller I D."
    ))
    response.add(get_digits)
    response.add(plivoxml.SpeakElement("No input received. Goodbye."))

    return xml_response(response.to_string())


# ── Route: /handle-input ──

@app.route("/handle-input", methods=["GET", "POST"])
def handle_input():
    digit = request.values.get("Digits", "")
    call_uuid = request.values.get("CallUUID", "unknown")
    caller = request.values.get("From", "unknown")

    app.logger.info("Input received: digit=%s, UUID=%s", digit, call_uuid)

    # Read session from Redis
    try:
        session_raw = r.get(f"call:{call_uuid}")
        if session_raw:
            session_data = json.loads(session_raw)
            caller = session_data.get("caller_number", caller)
    except redis.ConnectionError:
        app.logger.error("Redis unavailable — continuing without session")

    response = plivoxml.ResponseElement()

    if digit == "1":
        _update_session(call_uuid, "routed_sales")
        _update_call_log(call_uuid, "routed_sales")
        response.add(plivoxml.SpeakElement("Connecting to sales. Goodbye."))
        response.add(plivoxml.HangupElement())

    elif digit == "2":
        _update_session(call_uuid, "routed_support")
        _update_call_log(call_uuid, "routed_support")
        response.add(plivoxml.SpeakElement("Connecting to support. Goodbye."))
        response.add(plivoxml.HangupElement())

    elif digit == "3":
        _update_session(call_uuid, "read_caller_id")
        _update_call_log(call_uuid, "read_caller_id")
        spaced_number = " ".join(caller)
        response.add(plivoxml.SpeakElement(f"Your caller I D is {spaced_number}."))
        response.add(plivoxml.SpeakElement("Goodbye."))
        response.add(plivoxml.HangupElement())

    else:
        _update_session(call_uuid, "invalid_input")
        response.add(plivoxml.SpeakElement("Invalid option."))
        response.add(plivoxml.RedirectElement("/answer"))

    return xml_response(response.to_string())


# ── Route: /call-history ──

@app.route("/call-history/<phone_number>", methods=["GET"])
def call_history(phone_number):
    logs = CallLog.query.filter_by(caller_number=phone_number)\
        .order_by(CallLog.created_at.desc()).all()
    return jsonify([
        {
            "id": log.id,
            "call_uuid": log.call_uuid,
            "caller_number": log.caller_number,
            "called_number": log.called_number,
            "call_status": log.call_status,
            "created_at": log.created_at.isoformat(),
            "updated_at": log.updated_at.isoformat() if log.updated_at else None,
        }
        for log in logs
    ])


# ── Helpers ──

def _update_session(call_uuid, step):
    try:
        key = f"call:{call_uuid}"
        session_raw = r.get(key)
        if session_raw:
            session_data = json.loads(session_raw)
            session_data["step"] = step
            ttl = r.ttl(key)
            r.setex(key, max(ttl, 60), json.dumps(session_data))
    except redis.ConnectionError:
        app.logger.error("Redis unavailable — could not update session")


def _update_call_log(call_uuid, status):
    try:
        log = CallLog.query.filter_by(call_uuid=call_uuid).first()
        if log:
            log.call_status = status
            log.updated_at = datetime.utcnow()
            db.session.commit()
    except Exception as e:
        db.session.rollback()
        app.logger.error("DB error updating call log: %s", e)


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(port=5003)
