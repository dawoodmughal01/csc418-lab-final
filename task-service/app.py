import os
import time
import psycopg2
from flask import Flask, request, jsonify
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

def database_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "database"),
        database=os.getenv("DB_NAME", "taskdb"),
        user=os.getenv("DB_USER", "taskuser"),
        password=os.getenv("DB_PASSWORD", "taskpass")
    )

def prepare_database():
    for attempt in range(30):
        try:
            connection = database_connection()
            cursor = connection.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title VARCHAR(200) NOT NULL
                )
            """)
            connection.commit()
            cursor.close()
            connection.close()
            print("Database is ready")
            return
        except Exception as error:
            print("Waiting for database:", error)
            time.sleep(2)

    raise RuntimeError("Database connection failed")

@app.route("/health")
def health():
    return jsonify({"service": "task-service", "status": "healthy"})

@app.route("/tasks", methods=["GET", "POST"])
def tasks():
    connection = database_connection()
    cursor = connection.cursor()

    if request.method == "POST":
        data = request.get_json() or {}
        title = data.get("title", "").strip()

        if not title:
            cursor.close()
            connection.close()
            return jsonify({"error": "Task title is required"}), 400

        cursor.execute(
            "INSERT INTO tasks (title) VALUES (%s) RETURNING id",
            (title,)
        )
        task_id = cursor.fetchone()[0]
        connection.commit()
        cursor.close()
        connection.close()

        return jsonify({"id": task_id, "title": title}), 201

    cursor.execute("SELECT id, title FROM tasks ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    connection.close()

    return jsonify([
        {"id": row[0], "title": row[1]} for row in rows
    ])

if __name__ == "__main__":
    prepare_database()
    app.run(host="0.0.0.0", port=5001)
