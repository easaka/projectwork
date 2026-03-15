from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
import requests
from config import config
import os

web_bp = Blueprint("web", __name__)

@web_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("auth/login.html")

    # Handle login POST
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    role = request.form.get("role", "invigilator")

    if not username or not password:
        flash("Username and password are required", "error")
        return redirect(url_for("web.login"))

    try:
        # Call auth API
        api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/auth/login"
        response = requests.post(api_url, json={
            "username": username,
            "password": password
        })

        if response.status_code == 200:
            data = response.json()
            # Store tokens in session
            session["access_token"] = data["access_token"]
            session["refresh_token"] = data["refresh_token"]
            session["admin"] = data["admin"]
            session["role"] = role
            return redirect(url_for("web.dashboard"))
        else:
            error_data = response.json()
            flash(error_data.get("error", "Login failed"), "error")
            return redirect(url_for("web.login"))

    except requests.RequestException as e:
        flash(f"Connection error: {str(e)}", "error")
        return redirect(url_for("web.login"))

@web_bp.get("/dashboard")
def dashboard_page():
    # Fetch real stats from admin API
    try:
        api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/admin/stats"
        headers = {"Authorization": f"Bearer {session.get('access_token')}"}
        response = requests.get(api_url, headers=headers)

        if response.status_code == 200:
            stats = response.json()
        else:
            stats = {"students": 0, "sessions": 0, "verified": 0, "failed": 0}
    except:
        stats = {"students": 0, "sessions": 0, "verified": 0, "failed": 0}

    return render_template("dashboard/index.html", stats=stats)

@web_bp.route("/students/register", methods=["GET", "POST"])
def register_student():
    if request.method == "GET":
        return render_template("students/register.html")

    # Handle student registration POST
    try:
        # Get form data
        student_data = {
            "student_id": request.form.get("index_number"),
            "first_name": request.form.get("full_name").split()[0] if request.form.get("full_name") else "",
            "last_name": " ".join(request.form.get("full_name").split()[1:]) if request.form.get("full_name") and len(request.form.get("full_name").split()) > 1 else "",
            "email": request.form.get("email"),
            "phone": request.form.get("phone"),
            "department": request.form.get("department"),
            "course": request.form.get("programme"),
            "year_level": request.form.get("level")
        }

        # Get face images from hidden field (base64 encoded)
        face_images = []
        if request.form.get("face_captures_json"):
            import json
            captures = json.loads(request.form.get("face_captures_json"))
            face_images = [capture["dataUrl"] for capture in captures]

        if not face_images:
            flash("At least one face capture is required", "error")
            return redirect(url_for("web.register_student"))

        student_data["face_images"] = face_images

        # Call student registration API
        api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/students/register"
        headers = {"Authorization": f"Bearer {session.get('access_token')}"}
        response = requests.post(api_url, json=student_data, headers=headers)

        if response.status_code == 201:
            flash("Student registered successfully", "success")
            return redirect(url_for("web.dashboard"))
        else:
            error_data = response.json()
            flash(error_data.get("error", "Registration failed"), "error")
            return redirect(url_for("web.register_student"))

    except requests.RequestException as e:
        flash(f"Connection error: {str(e)}", "error")
        return redirect(url_for("web.register_student"))
    except Exception as e:
        flash(f"Error: {str(e)}", "error")
        return redirect(url_for("web.register_student"))

@web_bp.route("/exams/session", methods=["GET", "POST"])
def exam_session():
    if request.method == "GET":
        session_id = request.args.get("session_id", "1")
        # Fetch sessions from API
        try:
            api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/admin/sessions"
            headers = {"Authorization": f"Bearer {session.get('access_token')}"}
            response = requests.get(api_url, headers=headers)

            if response.status_code == 200:
                sessions_data = response.json()
                sessions = sessions_data.get("sessions", [])
            else:
                sessions = []
        except:
            sessions = []

        # Get selected session
        selected = None
        registered = []
        if session_id and sessions:
            selected = next((s for s in sessions if str(s["id"]) == session_id), None)
            if selected:
                # Fetch registered students for this session
                try:
                    api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/students"
                    headers = {"Authorization": f"Bearer {session.get('access_token')}"}
                    response = requests.get(api_url, headers=headers)

                    if response.status_code == 200:
                        students_data = response.json()
                        registered = [{"index": s["student_id"], "name": f"{s['first_name']} {s['last_name']}"} for s in students_data.get("students", [])]
                except:
                    registered = []

        return render_template(
            "exams/session.html",
            sessions=sessions,
            selected=selected,
            registered=registered
        )

    # Handle attendance verification POST
    try:
        data = request.get_json() or {}
        session_id = data.get("session_id")
        live_image = data.get("live_image")

        if not session_id or not live_image:
            return jsonify({"error": "session_id and live_image required"}), 400

        # Call attendance verification API
        api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/attendance/verify"
        payload = {
            "session_id": session_id,
            "live_image": live_image
        }
        response = requests.post(api_url, json=payload)

        if response.status_code == 200:
            result = response.json()
            return jsonify(result)
        else:
            error_data = response.json()
            return jsonify({"error": error_data.get("error", "Verification failed")}), 400

    except requests.RequestException as e:
        return jsonify({"error": f"Connection error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@web_bp.route("/attendance/logs", methods=["GET", "POST"])
def attendance_logs():
    if request.method == "GET":
        # For now, return the template - the frontend will make AJAX calls for data
        return render_template("attendance/logs.html")

    # Handle AJAX requests for attendance data
    try:
        # This could be extended to handle filtering parameters
        # For now, just return some sample data or fetch from API
        data = request.get_json() or {}

        # You could call the admin reports API here
        # api_url = f"http://localhost:{config[os.getenv('FLASK_ENV', 'development')].PORT}/api/admin/reports/attendance"
        # headers = {"Authorization": f"Bearer {session.get('access_token')}"}
        # response = requests.get(api_url, headers=headers, params=data)

        # For now, return sample data structure
        sample_data = {
            "sessions": [
                {
                    "id": 1,
                    "date": "2026-02-18",
                    "course": "ITM 401",
                    "time": "09:00",
                    "venue": "Main Hall",
                    "attendance": [
                        {"time": "09:02", "name": "Asare Ophielia", "index": "10300087", "status": "Verified"},
                        {"time": "09:05", "name": "Tetteh Darpoh Lemuel", "index": "10298741", "status": "Failed"}
                    ]
                }
            ]
        }

        return jsonify(sample_data)

    except Exception as e:
        return jsonify({"error": str(e)}), 500
