"""Face recognition engine for authentication"""
import face_recognition
import numpy as np
import cv2
from PIL import Image
import io
import logging
from config import Config

logger = logging.getLogger(__name__)


class FaceRecognitionEngine:
    """Core face recognition engine"""
    
    def __init__(self):
        self.tolerance = Config.FACE_ENCODING_TOLERANCE
        self.min_confidence = Config.MIN_FACE_DETECTION_CONFIDENCE
    
    def detect_face(self, image):
        """
        Detect face in image
        Returns: (success, face_location, face_encoding)
        """
        try:
            # Convert PIL Image to numpy array if needed
            if isinstance(image, Image.Image):
                image_array = np.array(image)
            elif isinstance(image, bytes):
                image_array = face_recognition.load_image_file(io.BytesIO(image))
            else:
                image_array = image
            
            # Convert RGB if needed
            if len(image_array.shape) == 3 and image_array.shape[2] == 4:
                image_array = cv2.cvtColor(image_array, cv2.COLOR_RGBA2RGB)
            
            # Detect face locations
            face_locations = face_recognition.face_locations(image_array, model='hog')
            
            if not face_locations:
                return False, None, None
            
            # Get the largest face
            face_location = max(face_locations, key=lambda loc: (loc[2] - loc[0]) * (loc[3] - loc[1]))
            
            # Get face encoding
            face_encodings = face_recognition.face_encodings(image_array, [face_location])
            
            if not face_encodings:
                return False, None, None
            
            return True, face_location, face_encodings[0]
        
        except Exception as e:
            logger.error(f"Face detection error: {str(e)}")
            return False, None, None
    
    def capture_multiple_angles(self, images):
        """
        Capture and validate multiple angle face encodings
        Args:
            images: List of image data (bytes, PIL Image, or numpy array)
        Returns:
            List of face encodings if successful, None otherwise
        """
        encodings = []
        
        for idx, image in enumerate(images):
            success, _, encoding = self.detect_face(image)
            if success:
                encodings.append(encoding)
            else:
                logger.warning(f"Failed to detect face in image {idx + 1}")
        
        if len(encodings) < Config.REQUIRED_ANGLES:
            logger.error(f"Insufficient face encodings: {len(encodings)}/{Config.REQUIRED_ANGLES}")
            return None
        
        return encodings
    
    def verify_identity(self, live_image, stored_encodings):
        """
        Verify identity by comparing live image with stored encodings
        Args:
            live_image: Live captured image
            stored_encodings: List of stored face encodings
        Returns:
            (is_match, confidence_score)
        """
        success, _, live_encoding = self.detect_face(live_image)
        
        if not success:
            return False, 0.0
        
        if not stored_encodings:
            return False, 0.0
        
        # Compare with all stored encodings
        distances = []
        for stored_encoding in stored_encodings:
            distance = face_recognition.face_distance([stored_encoding], live_encoding)[0]
            distances.append(distance)
        
        # Use the best match (lowest distance)
        min_distance = min(distances)
        confidence = max(0.0, 1.0 - min_distance)
        
        # Check if match is within tolerance
        is_match = min_distance <= self.tolerance
        
        return is_match, confidence
    
    def validate_image_quality(self, image):
        """
        Validate image quality for face recognition
        Returns: (is_valid, message)
        """
        try:
            if isinstance(image, Image.Image):
                width, height = image.size
            elif isinstance(image, bytes):
                img = Image.open(io.BytesIO(image))
                width, height = img.size
            else:
                height, width = image.shape[:2]
            
            # Minimum resolution check
            if width < 200 or height < 200:
                return False, "Image resolution too low. Minimum 200x200 required."
            
            # Check if face is detected
            success, face_location, _ = self.detect_face(image)
            if not success:
                return False, "No face detected in image."
            
            # Check face size (should be at least 10% of image)
            if isinstance(image, Image.Image):
                img_array = np.array(image)
            elif isinstance(image, bytes):
                img_array = face_recognition.load_image_file(io.BytesIO(image))
            else:
                img_array = image
            
            img_height, img_width = img_array.shape[:2]
            top, right, bottom, left = face_location
            face_width = right - left
            face_height = bottom - top
            
            face_area_ratio = (face_width * face_height) / (img_width * img_height)
            
            if face_area_ratio < 0.05:  # Face should be at least 5% of image
                return False, "Face too small in image."
            
            return True, "Image quality acceptable"
        
        except Exception as e:
            logger.error(f"Image validation error: {str(e)}")
            return False, f"Image validation failed: {str(e)}"
