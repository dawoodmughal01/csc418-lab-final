import os
import requests
from flask import Flask, request, redirect, render_template_string
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

TASK_SERVICE_URL = os.getenv(
    "TASK_SERVICE_URL",
    "http://task-service:5001"
)

STATS_SERVICE_URL = os.getenv(
    "STATS_SERVICE_URL",
    "http://stats-service:5002"
)

PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Cloud Task Tracker</title>
    <style>
        body {
            font-family: Arial;
            background: #eef2f7;
            margin: 40px;
        }
        .box {
            background: white;
            max-width: 700px;
            margin: auto;
            padding: 25px;
            border-radius: 10px;
        }
        input {
            padding: 10px;
            width: 70%;
        }
        button {
            padding: 10px 18px;
            background: #1f4e79;
            color: white;
            border: 0;
        }
        li {
            padding: 7px;
        }
    </style>
</head>
<body>
<div class="box">
    <h1>Cloud Task Tracker</h1>
    <h2 id="release-version">Release v2 – Rolling Update</h2>
    <h3>M Dawood Iqbal – SP23-BSE-032</h3>

    <form method="POST" action="/add">
        <input id="task-title" name="title"
               placeholder="Enter a task" required>
        <button id="add-button" type="submit">Add Task</button>
    </form>

    <h3 id="task-count">Total tasks: {{ total }}</h3>

    <ul id="task-list">
    {% for task in tasks %}
        <li>{{ task.title }}</li>
    {% else %}
        <li>No tasks have been added.</li>
    {% endfor %}
    </ul>
</div>
</body>
</html>
"""

@app.route("/")
def home():
    tasks = []
    total = 0

    try:
        tasks = requests.get(
            f"{TASK_SERVICE_URL}/tasks",
            timeout=5
        ).json()

        total = requests.get(
            f"{STATS_SERVICE_URL}/stats",
            timeout=5
        ).json().get("total_tasks", 0)
    except Exception as error:
        print("Service connection error:", error)

    return render_template_string(
        PAGE,
        tasks=tasks,
        total=total
    )

@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()

    if title:
        requests.post(
            f"{TASK_SERVICE_URL}/tasks",
            json={"title": title},
            timeout=5
        )

    return redirect("/")

@app.route("/health")
def health():
    return {"service": "frontend", "status": "healthy"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
