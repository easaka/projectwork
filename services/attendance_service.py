"""Attendance tracking service"""
from models.attendance import Attendance, ExaminationSession
from models.student import Student
from services.student_service import StudentService
from utils.face_recognition_engine import FaceRecognitionEngine
from app import db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AttendanceService:
    """Service for attendance operations"""
    
    def __init__(self):
        self.face_engine = FaceRecognitionEngine()
        self.student_service = StudentService()
    
    def verify_and_record_attendance(self, live_image, session_id, student_id=None, ip_address=None, device_info=None):
        """
        Verify student identity and record attendance
        Args:
            live_image: Live captured image
            session_id: Examination session ID
            student_id: Optional student ID for verification
            ip_address: Client IP address
            device_info: Device information
        Returns:
            (success, attendance_object or error_message, confidence_score)
        """
        try:
            # Check session exists and is active
            session = ExaminationSession.query.get(session_id)
            if not session:
                return False, "Examination session not found", 0.0
            
            if not session.is_active:
                return False, "Examination session is not active", 0.0
            
            # Check if session is within time range
            now = datetime.utcnow()
            if now < session.start_time:
                return False, "Examination session has not started", 0.0
            
            if now > session.end_time:
                return False, "Examination session has ended", 0.0
            
            # If student_id provided, verify against that student
            if student_id:
                student = self.student_service.get_student(student_id)
                if not student:
                    return False, "Student not found", 0.0
                
                if not student.is_active:
                    return False, "Student account is inactive", 0.0
                
                stored_encodings = student.get_face_encodings()
                is_match, confidence = self.face_engine.verify_identity(live_image, stored_encodings)
                
                if not is_match:
                    return False, f"Identity verification failed. Confidence: {confidence:.2f}", confidence
                
                # Check if already attended
                existing = Attendance.query.filter_by(
                    student_id=student.id,
                    session_id=session_id
                ).first()
                
                if existing:
                    return False, "Attendance already recorded for this session", confidence
                
                # Record attendance
                attendance = Attendance(
                    student_id=student.id,
                    session_id=session_id,
                    verification_confidence=confidence,
                    ip_address=ip_address,
                    device_info=device_info
                )
                
                db.session.add(attendance)
                db.session.commit()
                
                logger.info(f"Attendance recorded: Student {student.student_id} for session {session_id}")
                return True, attendance, confidence
            
            else:
                # Search all students for match
                students = self.student_service.get_all_students(active_only=True)
                best_match = None
                best_confidence = 0.0
                
                for student in students:
                    stored_encodings = student.get_face_encodings()
                    is_match, confidence = self.face_engine.verify_identity(live_image, stored_encodings)
                    
                    if is_match and confidence > best_confidence:
                        best_match = student
                        best_confidence = confidence
                
                if not best_match:
                    return False, "No matching student found", 0.0
                
                # Check if already attended
                existing = Attendance.query.filter_by(
                    student_id=best_match.id,
                    session_id=session_id
                ).first()
                
                if existing:
                    return False, "Attendance already recorded for this session", best_confidence
                
                # Record attendance
                attendance = Attendance(
                    student_id=best_match.id,
                    session_id=session_id,
                    verification_confidence=best_confidence,
                    ip_address=ip_address,
                    device_info=device_info
                )
                
                db.session.add(attendance)
                db.session.commit()
                
                logger.info(f"Attendance recorded: Student {best_match.student_id} for session {session_id}")
                return True, attendance, best_confidence
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Attendance verification error: {str(e)}")
            return False, f"Verification failed: {str(e)}", 0.0
    
    def get_session_attendance(self, session_id):
        """Get all attendance records for a session"""
        try:
            session = ExaminationSession.query.get(session_id)
            if not session:
                return None
            
            attendances = Attendance.query.filter_by(session_id=session_id).all()
            return {
                'session': session.to_dict(),
                'attendances': [att.to_dict() for att in attendances],
                'total_count': len(attendances)
            }
        except Exception as e:
            logger.error(f"Get session attendance error: {str(e)}")
            return None
    
    def get_student_attendance_history(self, student_id):
        """Get attendance history for a student"""
        try:
            student = self.student_service.get_student(student_id)
            if not student:
                return None
            
            attendances = Attendance.query.filter_by(student_id=student.id).order_by(
                Attendance.timestamp.desc()
            ).all()
            
            return {
                'student': student.to_dict(),
                'attendances': [att.to_dict() for att in attendances],
                'total_count': len(attendances)
            }
        except Exception as e:
            logger.error(f"Get student attendance history error: {str(e)}")
            return None
    
    def create_session(self, session_data, created_by):
        """Create a new examination session"""
        try:
            session = ExaminationSession(
                session_name=session_data['session_name'],
                course_code=session_data.get('course_code'),
                venue=session_data.get('venue'),
                start_time=datetime.fromisoformat(session_data['start_time'].replace('Z', '+00:00')),
                end_time=datetime.fromisoformat(session_data['end_time'].replace('Z', '+00:00')),
                created_by=created_by
            )
            
            db.session.add(session)
            db.session.commit()
            
            logger.info(f"Session created: {session.session_name} by admin {created_by}")
            return True, session
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Create session error: {str(e)}")
            return False, f"Session creation failed: {str(e)}"
    
    def get_all_sessions(self, active_only=False):
        """Get all examination sessions"""
        try:
            query = ExaminationSession.query
            if active_only:
                query = query.filter_by(is_active=True)
            return query.order_by(ExaminationSession.start_time.desc()).all()
        except Exception as e:
            logger.error(f"Get all sessions error: {str(e)}")
            return []
