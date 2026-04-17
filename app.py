import sqlite3
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

DATABASE = "study_tracker.db"
STUDY_GOAL_HOURS = 100


def get_db_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            hours REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
        )
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("index.html")


# ----------------------------
# Study Sessions Endpoints
# ----------------------------

@app.route("/add-session", methods=["POST"])
def add_session():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    subject = data.get("subject")
    hours = data.get("hours")

    if not subject or not isinstance(subject, str):
        return jsonify({"error": "subject must be a non-empty string"}), 400

    if hours is None:
        return jsonify({"error": "hours is required"}), 400

    try:
        hours = float(hours)
    except (ValueError, TypeError):
        return jsonify({"error": "hours must be a number"}), 400

    if hours <= 0:
        return jsonify({"error": "hours must be greater than 0"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO sessions (subject, hours) VALUES (?, ?)",
        (subject.strip(), hours)
    )

    conn.commit()
    session_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "message": "Study session added successfully",
        "session": {
            "id": session_id,
            "subject": subject.strip(),
            "hours": hours
        }
    }), 201


@app.route("/sessions", methods=["GET"])
def get_sessions():
    conn = get_db_connection()
    sessions = conn.execute("SELECT * FROM sessions ORDER BY id DESC").fetchall()
    conn.close()

    sessions_list = [
        {
            "id": session["id"],
            "subject": session["subject"],
            "hours": session["hours"]
        }
        for session in sessions
    ]

    return jsonify(sessions_list)


@app.route("/delete-session/<int:session_id>", methods=["DELETE"])
def delete_session(session_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sessions WHERE id = ?", (session_id,))
    session = cursor.fetchone()

    if session is None:
        conn.close()
        return jsonify({"error": "Session not found"}), 404

    cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Session deleted successfully"})


@app.route("/clear-sessions", methods=["DELETE"])
def clear_sessions():
    conn = get_db_connection()
    conn.execute("DELETE FROM sessions")
    conn.commit()
    conn.close()

    return jsonify({"message": "All sessions cleared successfully"})


@app.route("/stats", methods=["GET"])
def get_stats():
    conn = get_db_connection()
    sessions = conn.execute("SELECT subject, hours FROM sessions").fetchall()
    conn.close()

    if not sessions:
        return jsonify({
            "total_hours": 0,
            "most_studied_subject": None
        })

    total_hours = sum(session["hours"] for session in sessions)

    subject_totals = {}
    for session in sessions:
        subject = session["subject"]
        subject_totals[subject] = subject_totals.get(subject, 0) + session["hours"]

    most_studied_subject = max(subject_totals, key=subject_totals.get)

    return jsonify({
        "total_hours": round(total_hours, 2),
        "most_studied_subject": most_studied_subject
    })


@app.route("/progress", methods=["GET"])
def get_progress():
    conn = get_db_connection()
    sessions = conn.execute("SELECT hours FROM sessions").fetchall()
    conn.close()

    total_hours = sum(session["hours"] for session in sessions)
    progress_percentage = (total_hours / STUDY_GOAL_HOURS) * 100

    return jsonify({
        "goal_hours": STUDY_GOAL_HOURS,
        "total_hours": round(total_hours, 2),
        "progress_percentage": round(progress_percentage, 2)
    })


# ----------------------------
# Study Planner Endpoints
# ----------------------------

@app.route("/add-plan", methods=["POST"])
def add_plan():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    title = data.get("title")
    subject = data.get("subject")
    due_date = data.get("due_date")

    if not title or not isinstance(title, str):
        return jsonify({"error": "title must be a non-empty string"}), 400

    if not subject or not isinstance(subject, str):
        return jsonify({"error": "subject must be a non-empty string"}), 400

    if not due_date or not isinstance(due_date, str):
        return jsonify({"error": "due_date is required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO plans (title, subject, due_date, status) VALUES (?, ?, ?, ?)",
        (title.strip(), subject.strip(), due_date.strip(), "Pending")
    )

    conn.commit()
    plan_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "message": "Study plan added successfully",
        "plan": {
            "id": plan_id,
            "title": title.strip(),
            "subject": subject.strip(),
            "due_date": due_date.strip(),
            "status": "Pending"
        }
    }), 201


@app.route("/plans", methods=["GET"])
def get_plans():
    conn = get_db_connection()
    plans = conn.execute("SELECT * FROM plans ORDER BY id DESC").fetchall()
    conn.close()

    plans_list = [
        {
            "id": plan["id"],
            "title": plan["title"],
            "subject": plan["subject"],
            "due_date": plan["due_date"],
            "status": plan["status"]
        }
        for plan in plans
    ]

    return jsonify(plans_list)


@app.route("/mark-plan-done/<int:plan_id>", methods=["PUT"])
def mark_plan_done(plan_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM plans WHERE id = ?", (plan_id,))
    plan = cursor.fetchone()

    if plan is None:
        conn.close()
        return jsonify({"error": "Plan not found"}), 404

    cursor.execute(
        "UPDATE plans SET status = ? WHERE id = ?",
        ("Done", plan_id)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Plan marked as done"})


@app.route("/delete-plan/<int:plan_id>", methods=["DELETE"])
def delete_plan(plan_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM plans WHERE id = ?", (plan_id,))
    plan = cursor.fetchone()

    if plan is None:
        conn.close()
        return jsonify({"error": "Plan not found"}), 404

    cursor.execute("DELETE FROM plans WHERE id = ?", (plan_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Plan deleted successfully"})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)