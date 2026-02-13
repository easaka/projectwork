"""Attendance tracking API routes"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from services.attendance_service import AttendanceService
from PIL import Image
import base64
import io
import logging

logger = logging.getLogger(__name__)

attendance_bp = Blueprint('attendance', __name__, url_prefix='/api/attendance')
attendance_service = AttendanceService()


def decode_image(image_data):
    """Decode base64 image data"""
    try:
        if isinstance(image_data, str):
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            image_bytes = base64.b64decode(image_data)
        else:
            image_bytes = image_data
        
        return Image.open(io.BytesIO(image_bytes))
    except Exception as e:
        logger.error(f"Image decode error: {str(e)}")
        return None


@attendance_bp.route('/verify', methods=['POST'])
def verify_attendance():
    """Verify identity and record attendance (public endpoint for exam stations)"""
    try:
        data = request.get_json()
        
        if not data or 'live_image' not in data or 'session_id' not in data:
            return jsonify({'error': 'live_image and session_id required'}), 400
        
        # Decode live image
        live_image = decode_image(data['live_image'])
        if not live_image:
            return jsonify({'error': 'Invalid image data'}), 400
        
        # Get client info
        ip_address = request.remote_addr
        device_info = request.headers.get('User-Agent', 'Unknown')
        
        # Verify and record
        success, result, confidence = attendance_service.verify_and_record_attendance(
            live_image=live_image,
            session_id=data['session_id'],
            student_id=data.get('student_id'),
            ip_address=ip_address,
            device_info=device_info
        )
        
        if success:
            return jsonify({
                'message': 'Attendance recorded successfully',
                'attendance': result.to_dict(),
                'confidence': confidence
            }), 200
        else:
            return jsonify({
                'error': result,
                'confidence': confidence
            }), 400
    
    except Exception as e:
        logger.error(f"Attendance verification API error: {str(e)}")
        return jsonify({'error': 'Verification failed'}), 500


@attendance_bp.route('/session/<int:session_id>', methods=['GET'])
@jwt_required()
def get_session_attendance(session_id):
    """Get attendance records for a session"""
    try:
        result = attendance_service.get_session_attendance(session_id)
        
        if not result:
            return jsonify({'error': 'Session not found'}), 404
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Get session attendance API error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve attendance'}), 500


@attendance_bp.route('/student/<student_id>', methods=['GET'])
@jwt_required()
def get_student_attendance(student_id):
    """Get attendance history for a student"""
    try:
        result = attendance_service.get_student_attendance_history(student_id)
        
        if not result:
            return jsonify({'error': 'Student not found'}), 404
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Get student attendance API error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve attendance history'}), 500
