"""Tests for utility modules"""
import unittest
from utils.encryption import encrypt_data, decrypt_data
from utils.face_recognition_engine import FaceRecognitionEngine
from PIL import Image
import numpy as np


class TestEncryption(unittest.TestCase):
    """Test cases for encryption utilities"""
    
    def test_encrypt_decrypt(self):
        """Test encryption and decryption"""
        original_data = "This is a test string with sensitive data"
        
        encrypted = encrypt_data(original_data)
        self.assertIsNotNone(encrypted)
        self.assertNotEqual(encrypted, original_data)
        
        decrypted = decrypt_data(encrypted)
        self.assertEqual(decrypted, original_data)
    
    def test_encrypt_empty_string(self):
        """Test encryption of empty string"""
        encrypted = encrypt_data("")
        self.assertIsNone(encrypted)
    
    def test_decrypt_invalid_data(self):
        """Test decryption of invalid data"""
        # This should handle gracefully
        try:
            result = decrypt_data("invalid_encrypted_data")
            # May return None or raise exception
        except Exception:
            pass  # Expected behavior


class TestFaceRecognitionEngine(unittest.TestCase):
    """Test cases for FaceRecognitionEngine"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.engine = FaceRecognitionEngine()
    
    def test_engine_initialization(self):
        """Test engine initialization"""
        self.assertIsNotNone(self.engine)
        self.assertIsNotNone(self.engine.tolerance)
        self.assertGreater(self.engine.tolerance, 0)
    
    def test_validate_image_quality_no_face(self):
        """Test image validation with no face"""
        # Create a simple image without a face
        image = Image.new('RGB', (400, 400), color='red')
        
        is_valid, message = self.engine.validate_image_quality(image)
        # Should fail because no face detected
        self.assertFalse(is_valid)
    
    def test_validate_image_quality_low_resolution(self):
        """Test image validation with low resolution"""
        # Create a small image
        image = Image.new('RGB', (100, 100), color='red')
        
        is_valid, message = self.engine.validate_image_quality(image)
        self.assertFalse(is_valid)
        self.assertIn('resolution', message.lower())


if __name__ == '__main__':
    unittest.main()
