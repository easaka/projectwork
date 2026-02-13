"""Tests for database models"""
import unittest
from datetime import datetime
from app import create_app, db
from models.student import Student
from models.admin import Admin
from models.attendance import Attendance, ExaminationSession


class TestModels(unittest.TestCase):
    """Test cases for database models"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
    
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_admin_model(self):
        """Test Admin model"""
        admin = Admin(
            username='testadmin',
            email='test@example.com',
            full_name='Test Admin',
            role='admin'
        )
        admin.set_password('testpass123')
        
        self.assertTrue(admin.check_password('testpass123'))
        self.assertFalse(admin.check_password('wrongpass'))
        
        db.session.add(admin)
        db.session.commit()
        
        retrieved = Admin.query.filter_by(username='testadmin').first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.email, 'test@example.com')
        self.assertEqual(retrieved.role, 'admin')
    
    def test_student_model(self):
        """Test Student model"""
        import json
        import numpy as np
        
        # Create test encodings
        test_encodings = [
            np.random.rand(128).astype(np.float64),
            np.random.rand(128).astype(np.float64),
            np.random.rand(128).astype(np.float64)
        ]
        
        student = Student(
            student_id='STU001',
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            department='CS',
            course='BSc CS',
            year_level='Year 3'
        )
        
        student.set_face_encodings(test_encodings)
        
        db.session.add(student)
        db.session.commit()
        
        retrieved = Student.query.filter_by(student_id='STU001').first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.first_name, 'John')
        
        # Test encoding retrieval
        encodings = retrieved.get_face_encodings()
        self.assertEqual(len(encodings), 3)
        self.assertEqual(len(encodings[0]), 128)
    
    def test_examination_session_model(self):
        """Test ExaminationSession model"""
        admin = Admin(
            username='admin',
            email='admin@example.com',
            full_name='Admin',
            role='admin'
        )
        admin.set_password('pass')
        db.session.add(admin)
        db.session.commit()
        
        session = ExaminationSession(
            session_name='Test Exam',
            course_code='CS101',
            venue='Hall A',
            start_time=datetime(2026, 2, 15, 9, 0, 0),
            end_time=datetime(2026, 2, 15, 12, 0, 0),
            created_by=admin.id
        )
        
        db.session.add(session)
        db.session.commit()
        
        retrieved = ExaminationSession.query.filter_by(session_name='Test Exam').first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.course_code, 'CS101')
        self.assertTrue(retrieved.is_active)
    
    def test_attendance_model(self):
        """Test Attendance model"""
        import numpy as np
        
        # Create admin
        admin = Admin(
            username='admin',
            email='admin@example.com',
            full_name='Admin',
            role='admin'
        )
        admin.set_password('pass')
        db.session.add(admin)
        db.session.commit()
        
        # Create session
        session = ExaminationSession(
            session_name='Test Exam',
            course_code='CS101',
            venue='Hall A',
            start_time=datetime(2026, 2, 15, 9, 0, 0),
            end_time=datetime(2026, 2, 15, 12, 0, 0),
            created_by=admin.id
        )
        db.session.add(session)
        db.session.commit()
        
        # Create student
        test_encodings = [np.random.rand(128).astype(np.float64) for _ in range(3)]
        student = Student(
            student_id='STU001',
            first_name='John',
            last_name='Doe',
            email='john@example.com'
        )
        student.set_face_encodings(test_encodings)
        db.session.add(student)
        db.session.commit()
        
        # Create attendance
        attendance = Attendance(
            student_id=student.id,
            session_id=session.id,
            verification_confidence=0.95,
            ip_address='127.0.0.1'
        )
        
        db.session.add(attendance)
        db.session.commit()
        
        retrieved = Attendance.query.filter_by(student_id=student.id).first()
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.verification_confidence, 0.95)
        self.assertEqual(retrieved.session_id, session.id)


if __name__ == '__main__':
    unittest.main()
