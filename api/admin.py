"""Administrator dashboard API routes"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.admin_service import AdminService
from services.attendance_service import AttendanceService
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')
admin_service = AdminService()
attendance_service = AttendanceService()


@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """Get system statistics"""
    try:
        stats = admin_service.get_system_stats()
        return jsonify(stats), 200
    
    except Exception as e:
        logger.error(f"Get stats API error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve statistics'}), 500


@admin_bp.route('/sessions', methods=['POST'])
@jwt_required()
def create_session():
    """Create a new examination session"""
    try:
        data = request.get_json()
        
        required_fields = ['session_name', 'start_time', 'end_time']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        admin_id = get_jwt_identity()
        success, result = attendance_service.create_session(data, admin_id)
        
        if success:
            return jsonify({
                'message': 'Session created successfully',
                'session': result.to_dict()
            }), 201
        else:
            return jsonify({'error': result}), 400
    
    except Exception as e:
        logger.error(f"Create session API error: {str(e)}")
        return jsonify({'error': 'Session creation failed'}), 500


@admin_bp.route('/sessions', methods=['GET'])
@jwt_required()
def list_sessions():
    """List all examination sessions"""
    try:
        active_only = request.args.get('active_only', 'false').lower() == 'true'
        sessions = attendance_service.get_all_sessions(active_only=active_only)
        
        return jsonify({
            'sessions': [s.to_dict() for s in sessions],
            'total': len(sessions)
        }), 200
    
    except Exception as e:
        logger.error(f"List sessions API error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve sessions'}), 500


@admin_bp.route('/sessions/<int:session_id>', methods=['GET'])
@jwt_required()
def get_session(session_id):
    """Get session details"""
    try:
        sessions = attendance_service.get_all_sessions(active_only=False)
        session = next((s for s in sessions if s.id == session_id), None)
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        return jsonify({'session': session.to_dict()}), 200
    
    except Exception as e:
        logger.error(f"Get session API error: {str(e)}")
        return jsonify({'error': 'Failed to retrieve session'}), 500


@admin_bp.route('/reports/attendance', methods=['GET'])
@jwt_required()
def generate_attendance_report():
    """Generate attendance report"""
    try:
        session_id = request.args.get('session_id', type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        student_id = request.args.get('student_id', type=int)
        
        # Parse dates
        start_date_obj = None
        end_date_obj = None
        
        if start_date:
            try:
                start_date_obj = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            except:
                return jsonify({'error': 'Invalid start_date format'}), 400
        
        if end_date:
            try:
                end_date_obj = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            except:
                return jsonify({'error': 'Invalid end_date format'}), 400
        
        report = admin_service.generate_attendance_report(
            session_id=session_id,
            start_date=start_date_obj,
            end_date=end_date_obj,
            student_id=student_id
        )
        
        if report is None:
            return jsonify({'error': 'Failed to generate report'}), 500
        
        return jsonify(report), 200
    
    except Exception as e:
        logger.error(f"Generate report API error: {str(e)}")
        return jsonify({'error': 'Report generation failed'}), 500
