from flask import Flask, request, jsonify
import logging

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/webhook-test", methods=["POST"])
def webhook_test():
    data = request.get_json(silent=True) or request.form.to_dict() or request.data.decode()
    app.logger.info("Webhook received data: %s", data)
    return jsonify({"received": True})


if __name__ == "__main__":
    app.run(port=5000)
