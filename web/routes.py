from flask import Blueprint, render_template

web_bp = Blueprint("web", __name__)

@web_bp.get("/login")
def login_page():
    return render_template("auth/login.html")

@web_bp.get("/dashboard")
def dashboard_page():
    return render_template("dashboard/index.html")

@web_bp.get("/students/register")
def register_student_page():
    return render_template("students/register.html")

@web_bp.get("/exams/session")
def exam_session_page():
    return render_template("exams/session.html")

@web_bp.get("/attendance/logs")
def attendance_logs_page():
    return render_template("attendance/logs.html")
