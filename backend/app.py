from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from config import Config

app = Flask(__name__)
CORS(app)

db = mysql.connector.connect(
    host=Config.DB_HOST,
    user=Config.DB_USER,
    password=Config.DB_PASSWORD,
    database=Config.DB_NAME
)

# -------------------------
# GET TASKS (Filter + Pagination)
# -------------------------
@app.route("/tasks", methods=["GET"])
def get_tasks():
    status = request.args.get("status")   # pending / completed
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 5))
    offset = (page - 1) * limit

    cursor = db.cursor(dictionary=True)

    if status:
        cursor.execute(
            "SELECT * FROM tasks WHERE status=%s LIMIT %s OFFSET %s",
            (status, limit, offset)
        )
        cursor.execute(
            "SELECT COUNT(*) as total FROM tasks WHERE status=%s",
            (status,)
        )
    else:
        cursor.execute(
            "SELECT * FROM tasks LIMIT %s OFFSET %s",
            (limit, offset)
        )
        cursor.execute(
            "SELECT COUNT(*) as total FROM tasks"
        )

    tasks = cursor.fetchall()

    # Get total count separately
    cursor = db.cursor(dictionary=True)
    if status:
        cursor.execute("SELECT COUNT(*) as total FROM tasks WHERE status=%s", (status,))
    else:
        cursor.execute("SELECT COUNT(*) as total FROM tasks")

    total = cursor.fetchone()["total"]

    return jsonify({
        "page": page,
        "limit": limit,
        "total": total,
        "tasks": tasks
    })


# -------------------------
# ADD TASK
# -------------------------
@app.route("/tasks", methods=["POST"])
def add_task():
    data = request.json
    cursor = db.cursor()
    cursor.execute("INSERT INTO tasks (title) VALUES (%s)", (data["title"],))
    db.commit()
    return jsonify({"message": "Task added"}), 201


# -------------------------
# COMPLETE TASK
# -------------------------
@app.route("/tasks/<int:id>", methods=["PUT"])
def update_task(id):
    cursor = db.cursor()
    cursor.execute("UPDATE tasks SET status='completed' WHERE id=%s", (id,))
    db.commit()
    return jsonify({"message": "Task updated"})


# -------------------------
# DELETE TASK
# -------------------------
@app.route("/tasks/<int:id>", methods=["DELETE"])
def delete_task(id):
    cursor = db.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=%s", (id,))
    db.commit()
    return jsonify({"message": "Task deleted"})


if __name__ == "__main__":
    app.run(debug=True)