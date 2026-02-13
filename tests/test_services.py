"""Tests for service layer"""
import unittest
from datetime import datetime
from app import create_app, db
from services.admin_service import AdminService
from services.student_service import StudentService
from services.attendance_service import AttendanceService
from models.admin import Admin
from models.student import Student
from models.attendance import ExaminationSession
import numpy as np
from PIL import Image


class TestAdminService(unittest.TestCase):
    """Test cases for AdminService"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.service = AdminService()
    
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_create_admin(self):
        """Test admin creation"""
        admin_data = {
            'username': 'testadmin',
            'email': 'test@example.com',
            'full_name': 'Test Admin',
            'password': 'testpass123',
            'role': 'admin'
        }
        
        success, result = self.service.create_admin(admin_data)
        self.assertTrue(success)
        self.assertIsInstance(result, Admin)
        self.assertEqual(result.username, 'testadmin')
    
    def test_authenticate_admin(self):
        """Test admin authentication"""
        admin_data = {
            'username': 'testadmin',
            'email': 'test@example.com',
            'full_name': 'Test Admin',
            'password': 'testpass123',
            'role': 'admin'
        }
        self.service.create_admin(admin_data)
        
        success, admin = self.service.authenticate_admin('testadmin', 'testpass123')
        self.assertTrue(success)
        self.assertIsNotNone(admin)
        
        success, admin = self.service.authenticate_admin('testadmin', 'wrongpass')
        self.assertFalse(success)
    
    def test_get_system_stats(self):
        """Test system statistics"""
        stats = self.service.get_system_stats()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_students', stats)
        self.assertIn('total_sessions', stats)
        self.assertIn('total_attendances', stats)


class TestStudentService(unittest.TestCase):
    """Test cases for StudentService"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.service = StudentService()
    
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_get_student(self):
        """Test getting student"""
        # Create student directly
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
        
        retrieved = self.service.get_student('STU001')
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.student_id, 'STU001')
        
        retrieved = self.service.get_student(999)
        self.assertIsNone(retrieved)
    
    def test_get_all_students(self):
        """Test getting all students"""
        # Create multiple students
        for i in range(3):
            test_encodings = [np.random.rand(128).astype(np.float64) for _ in range(3)]
            student = Student(
                student_id=f'STU{i:03d}',
                first_name=f'Student{i}',
                last_name='Test',
                email=f'student{i}@example.com'
            )
            student.set_face_encodings(test_encodings)
            db.session.add(student)
        db.session.commit()
        
        students = self.service.get_all_students()
        self.assertEqual(len(students), 3)
        
        students = self.service.get_all_students(active_only=True)
        self.assertEqual(len(students), 3)


class TestAttendanceService(unittest.TestCase):
    """Test cases for AttendanceService"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.app = create_app('development')
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.service = AttendanceService()
        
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
        self.admin_id = admin.id
    
    def tearDown(self):
        """Clean up after tests"""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()
    
    def test_create_session(self):
        """Test session creation"""
        session_data = {
            'session_name': 'Test Exam',
            'course_code': 'CS101',
            'venue': 'Hall A',
            'start_time': '2026-02-15T09:00:00Z',
            'end_time': '2026-02-15T12:00:00Z'
        }
        
        success, result = self.service.create_session(session_data, self.admin_id)
        self.assertTrue(success)
        self.assertIsNotNone(result)
        self.assertEqual(result.session_name, 'Test Exam')
    
    def test_get_all_sessions(self):
        """Test getting all sessions"""
        session_data = {
            'session_name': 'Test Exam',
            'course_code': 'CS101',
            'venue': 'Hall A',
            'start_time': '2026-02-15T09:00:00Z',
            'end_time': '2026-02-15T12:00:00Z'
        }
        self.service.create_session(session_data, self.admin_id)
        
        sessions = self.service.get_all_sessions()
        self.assertEqual(len(sessions), 1)


if __name__ == '__main__':
    unittest.main()
