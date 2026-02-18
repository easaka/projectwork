"""Main application file"""
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask import request, render_template
from flask_cors import CORS
from config import config
from utils.logger import setup_logger
import os
from web import web_bp

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()

# Setup logger
logger = setup_logger()


def create_app(config_name=None):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    config_name = config_name or os.getenv('FLASK_ENV', 'development')
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)  # Enable CORS for all routes
    
    # Register blueprints
    from api.auth import auth_bp
    from api.students import students_bp
    from api.attendance import attendance_bp
    from api.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(attendance_bp)
    app.register_blueprint(admin_bp)

    # ✅ Web pages blueprint (HTML)
    app.register_blueprint(web_bp)
    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Bad request'}), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'error': 'Unauthorized'}), 401
    
    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Resource not found"}), 404
        return render_template("errors/404.html"), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        logger.error(f"Internal server error: {str(error)}")
        return jsonify({'error': 'Internal server error'}), 500
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'healthy', 'service': 'Facial Recognition Attendance System'}), 200
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        return jsonify({
            'message': 'Facial Recognition Attendance System API',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'students': '/api/students',
                'attendance': '/api/attendance',
                'admin': '/api/admin'
            }
        }), 200
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default admin if none exists
        from models.admin import Admin
        if Admin.query.count() == 0:
            default_admin = Admin(
                username='admin',
                email='admin@example.com',
                full_name='System Administrator',
                role='super_admin'
            )
            default_admin.set_password('admin123')  # Change in production!
            db.session.add(default_admin)
            db.session.commit()
            logger.info("Default admin user created: username='admin', password='admin123'")
    
    logger.info("Application initialized successfully")
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
