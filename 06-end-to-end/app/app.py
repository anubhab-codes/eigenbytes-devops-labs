from flask import Flask, jsonify
import os
import socket

app = Flask(__name__)

# Simple in-memory counter — resets on pod restart
# Demonstrates stateless application behaviour in Kubernetes
_counter = {"visits": 0}

@app.route("/")
def home():
    _counter["visits"] += 1
    return jsonify({
        "message": "Hello from EigenBytes DevOps Labs",
        "hostname": socket.gethostname(),   # shows which pod handled the request
        "visits": _counter["visits"],        # resets on restart — shows stateless nature
        "version": os.environ.get("APP_VERSION", "1.0.0"),
        "env": os.environ.get("APP_ENV", "development"),
    })

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
