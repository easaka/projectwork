"""Admin service for dashboard and management"""
from models.admin import Admin
from models.student import Student
from models.attendance import Attendance, ExaminationSession
from app import db
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class AdminService:
    """Service for admin operations"""
    
    def create_admin(self, admin_data):
        """Create a new admin user"""
        try:
            # Check if username exists
            existing = Admin.query.filter_by(username=admin_data['username']).first()
            if existing:
                return False, "Username already exists"
            
            # Check if email exists
            existing_email = Admin.query.filter_by(email=admin_data['email']).first()
            if existing_email:
                return False, "Email already exists"
            
            admin = Admin(
                username=admin_data['username'],
                email=admin_data['email'],
                full_name=admin_data['full_name'],
                role=admin_data.get('role', 'admin')
            )
            admin.set_password(admin_data['password'])
            
            db.session.add(admin)
            db.session.commit()
            
            logger.info(f"Admin created: {admin.username}")
            return True, admin
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Create admin error: {str(e)}")
            return False, f"Admin creation failed: {str(e)}"
    
    def authenticate_admin(self, username, password):
        """Authenticate admin user"""
        try:
            admin = Admin.query.filter_by(username=username).first()
            
            if not admin:
                return False, None
            
            if not admin.is_active:
                return False, None
            
            if not admin.check_password(password):
                return False, None
            
            # Update last login
            admin.last_login = datetime.utcnow()
            db.session.commit()
            
            return True, admin
        
        except Exception as e:
            logger.error(f"Admin authentication error: {str(e)}")
            return False, None
    
    def get_system_stats(self):
        """Get system statistics for dashboard"""
        try:
            stats = {
                'total_students': Student.query.count(),
                'active_students': Student.query.filter_by(is_active=True).count(),
                'total_sessions': ExaminationSession.query.count(),
                'active_sessions': ExaminationSession.query.filter_by(is_active=True).count(),
                'total_attendances': Attendance.query.count(),
                'today_attendances': Attendance.query.filter(
                    Attendance.timestamp >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
                ).count(),
                'this_week_attendances': Attendance.query.filter(
                    Attendance.timestamp >= datetime.utcnow() - timedelta(days=7)
                ).count(),
                'this_month_attendances': Attendance.query.filter(
                    Attendance.timestamp >= datetime.utcnow() - timedelta(days=30)
                ).count()
            }
            
            return stats
        
        except Exception as e:
            logger.error(f"Get system stats error: {str(e)}")
            return {}
    
    def generate_attendance_report(self, session_id=None, start_date=None, end_date=None, student_id=None):
        """Generate attendance report"""
        try:
            query = Attendance.query
            
            if session_id:
                query = query.filter_by(session_id=session_id)
            
            if student_id:
                query = query.filter_by(student_id=student_id)
            
            if start_date:
                query = query.filter(Attendance.timestamp >= start_date)
            
            if end_date:
                query = query.filter(Attendance.timestamp <= end_date)
            
            attendances = query.order_by(Attendance.timestamp.desc()).all()
            
            report = {
                'generated_at': datetime.utcnow().isoformat(),
                'filters': {
                    'session_id': session_id,
                    'start_date': start_date.isoformat() if start_date else None,
                    'end_date': end_date.isoformat() if end_date else None,
                    'student_id': student_id
                },
                'total_records': len(attendances),
                'attendances': [att.to_dict() for att in attendances]
            }
            
            return report
        
        except Exception as e:
            logger.error(f"Generate attendance report error: {str(e)}")
            return None
