import os
import requests
from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

TASK_SERVICE_URL = os.getenv(
    "TASK_SERVICE_URL",
    "http://task-service:5001"
)

@app.route("/health")
def health():
    return jsonify({"service": "stats-service", "status": "healthy"})

@app.route("/stats")
def statistics():
    try:
        response = requests.get(
            f"{TASK_SERVICE_URL}/tasks",
            timeout=5
        )
        response.raise_for_status()
        tasks = response.json()

        return jsonify({
            "service": "stats-service",
            "total_tasks": len(tasks)
        })
    except Exception as error:
        return jsonify({
            "error": str(error),
            "total_tasks": 0
        }), 503

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)
