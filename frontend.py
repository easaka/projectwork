from flask import Flask, render_template, redirect, url_for, request, session, abort
from functools import wraps
from datetime import date, datetime, timedelta
from collections import defaultdict

app = Flask(__name__)
app.secret_key = "dev-secret-change-this"

SESSIONS = [
    {"id": "S1", "course": "ITM 401", "title": "Information Security", "time": "09:00 - 12:00", "venue": "Hall A"},
    {"id": "S2", "course": "MIS 203", "title": "Systems Analysis", "time": "13:00 - 16:00", "venue": "Auditorium"},
]

REGISTRATIONS = {
    "S1": [
        {"index": "10300087", "name": "Asare Ophielia", "program": "BSc ITM", "level": "400"},
        {"index": "10299663", "name": "Koranteng Joshua", "program": "BSc ITM", "level": "400"},
    ],
    "S2": [
        {"index": "10298741", "name": "Tetteh Darpoh Lemuel", "program": "BSc ITM", "level": "200"},
    ]
}

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper


@app.get("/")
def home():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("auth/login.html")  

    # FRONTEND-ONLY DEMO: accept any credentials
    email = request.form.get("email", "").strip().lower()
    role = request.form.get("role", "invigilator").strip().lower()

    if role not in ("admin", "invigilator"):
        role = "invigilator"

    session["user_email"] = email or "demo@upsa.edu.gh"
    session["role"] = role

    return redirect(url_for("dashboard"))


@app.get("/dashboard")
def dashboard():
    stats = {"students": 12450, "sessions": len(SESSIONS), "verified": 0, "failed": 0}
    return render_template("dashboard/index.html", title="Dashboard", stats=stats)

@app.get("/students/register")
def register_student():
    return render_template("students/register.html", title="Register Student")

@app.get("/exams/session")
def exam_session():
    session_id = request.args.get("session_id", "S1")
    selected = next((s for s in SESSIONS if s["id"] == session_id), None)
    registered = REGISTRATIONS.get(session_id, [])
    return render_template(
        "exams/session.html",
        title="Live Verification",
        sessions=SESSIONS,
        selected=selected,
        registered=registered
    )

def _parse_date(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except Exception:
        return None
    
@app.route("/attendance/logs")
def attendance_logs():
    return render_template("attendance/logs.html")

@app.route("/students")
def students_directory():
    return render_template("students/students_directory.html")

@app.route("/admin/invigilators/new")
@admin_required
def add_invigilator():
    if not admin_required():
        abort(403)  # forbidden
    return render_template("add_invigilator.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))




##@app.route("/attendance/logs")
##def attendance_logs():
##    today = date.today()
##    from_date = _parse_date(request.args.get("from")) or (today - timedelta(days=6))
##    to_date = _parse_date(request.args.get("to")) or today
##
##    # ---- YOU MUST REPLACE THESE 3 LINES WITH YOUR OWN DATA SOURCES ----
##    sessions = get_sessions(from_date, to_date)  # list of sessions
##    # Each session must have: id, course, time, venue, session_date (date)
##    # -----------------------------------------------------------------
##
##    grouped = []
##    day_map = defaultdict(list)
##
##    for s in sessions:
##        session_id = s["id"] if isinstance(s, dict) else s.id
##        course = s["course"] if isinstance(s, dict) else s.course
##        time_ = s["time"] if isinstance(s, dict) else s.time
##        venue = s["venue"] if isinstance(s, dict) else s.venue
##        session_date = s["session_date"] if isinstance(s, dict) else s.session_date
##
##        # ---- YOU MUST REPLACE THESE TWO WITH YOUR OWN FUNCTIONS ----
##        registered = get_registered_students(session_id)  # list of {student_id/name/index}
##        logs = get_attendance_logs(session_id)            # list of {student_id/status/time}
##        # -----------------------------------------------------------
##
##        # Make latest log per student (if multiple scans exist)
##        latest = {}
##        for l in sorted(logs, key=lambda x: x["time"], reverse=True):
##            if l["student_id"] not in latest:
##                latest[l["student_id"]] = l
##
##        roster = []
##        counts = {"registered": 0, "verified": 0, "failed": 0, "not_verified": 0}
##
##        for st in registered:
##            counts["registered"] += 1
##            st_id = st["student_id"]
##
##            if st_id in latest:
##                status = "Verified" if str(latest[st_id]["status"]).lower() == "verified" else "Failed"
##                t = latest[st_id]["time"]
##                time_str = t.strftime("%H:%M:%S") if hasattr(t, "strftime") else str(t)
##            else:
##                status = "Not Verified"
##                time_str = "—"
##
##            if status == "Verified":
##                counts["verified"] += 1
##            elif status == "Failed":
##                counts["failed"] += 1
##            else:
##                counts["not_verified"] += 1
##
##            roster.append({
##                "time": time_str,
##                "name": st["name"],
##                "index": st["index"],
##                "course": course,
##                "status": status
##            })
##
##        label = f"{course} ({time_}) - {venue}"
##        day_map[session_date].append({
##            "id": session_id,
##            "label": label,
##            "counts": counts,
##            "roster": roster
##        })
##
##    for d in sorted(day_map.keys(), reverse=True):
##        grouped.append({"date": d, "sessions": day_map[d]})
##
##    return render_template(
##        "attendance_logs.html",
##        grouped=grouped,
##        from_date=from_date,
##        to_date=to_date
##    )

if __name__ == "__main__":
    app.run(debug=True)
