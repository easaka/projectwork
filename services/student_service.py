"""Student registration and management service"""
from models.student import Student
from utils.face_recognition_engine import FaceRecognitionEngine
from app import db
import logging

logger = logging.getLogger(__name__)


class StudentService:
    """Service for student operations"""
    
    def __init__(self):
        self.face_engine = FaceRecognitionEngine()
    
    def register_student(self, student_data, face_images):
        """
        Register a new student with facial biometric data
        Args:
            student_data: Dictionary with student information
            face_images: List of image data for multiple angles
        Returns:
            (success, student_object or error_message)
        """
        try:
            # Check if student already exists
            existing_student = Student.query.filter_by(
                student_id=student_data['student_id']
            ).first()
            
            if existing_student:
                return False, "Student ID already exists"
            
            existing_email = Student.query.filter_by(
                email=student_data['email']
            ).first()
            
            if existing_email:
                return False, "Email already registered"
            
            # Validate and capture face encodings
            face_encodings = self.face_engine.capture_multiple_angles(face_images)
            
            if not face_encodings:
                return False, f"Failed to capture sufficient face data. Required: {len(face_images)} angles"
            
            # Validate image quality for each image
            for idx, image in enumerate(face_images):
                is_valid, message = self.face_engine.validate_image_quality(image)
                if not is_valid:
                    return False, f"Image {idx + 1} validation failed: {message}"
            
            # Create student
            student = Student(
                student_id=student_data['student_id'],
                first_name=student_data['first_name'],
                last_name=student_data['last_name'],
                email=student_data['email'],
                phone=student_data.get('phone'),
                department=student_data.get('department'),
                course=student_data.get('course'),
                year_level=student_data.get('year_level')
            )
            
            student.set_face_encodings(face_encodings)
            
            db.session.add(student)
            db.session.commit()
            
            logger.info(f"Student registered: {student.student_id}")
            return True, student
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Student registration error: {str(e)}")
            return False, f"Registration failed: {str(e)}"
    
    def get_student(self, student_id):
        """Get student by ID or student_id"""
        try:
            if isinstance(student_id, int):
                student = Student.query.get(student_id)
            else:
                student = Student.query.filter_by(student_id=student_id).first()
            
            return student
        except Exception as e:
            logger.error(f"Get student error: {str(e)}")
            return None
    
    def get_all_students(self, active_only=True):
        """Get all students"""
        try:
            query = Student.query
            if active_only:
                query = query.filter_by(is_active=True)
            return query.all()
        except Exception as e:
            logger.error(f"Get all students error: {str(e)}")
            return []
    
    def update_student(self, student_id, update_data):
        """Update student information"""
        try:
            student = self.get_student(student_id)
            if not student:
                return False, "Student not found"
            
            # Update fields
            for key, value in update_data.items():
                if hasattr(student, key) and key != 'id' and key != 'face_encodings':
                    setattr(student, key, value)
            
            db.session.commit()
            logger.info(f"Student updated: {student.student_id}")
            return True, student
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Update student error: {str(e)}")
            return False, f"Update failed: {str(e)}"
    
    def deactivate_student(self, student_id):
        """Deactivate a student"""
        try:
            student = self.get_student(student_id)
            if not student:
                return False, "Student not found"
            
            student.is_active = False
            db.session.commit()
            logger.info(f"Student deactivated: {student.student_id}")
            return True, student
        
        except Exception as e:
            db.session.rollback()
            logger.error(f"Deactivate student error: {str(e)}")
            return False, f"Deactivation failed: {str(e)}"
