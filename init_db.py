"""Database initialization script"""
from app import create_app, db
from models import Student, Attendance, ExaminationSession, Admin

def init_database():
    """Initialize database with tables"""
    app = create_app()
    
    with app.app_context():
        # Drop all tables (use with caution!)
        # db.drop_all()
        
        # Create all tables
        db.create_all()
        
        print("Database initialized successfully!")
        
        # Create default admin
        if Admin.query.count() == 0:
            admin = Admin(
                username='admin',
                email='admin@example.com',
                full_name='System Administrator',
                role='super_admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin created: username='admin', password='admin123'")

if __name__ == '__main__':
    init_database()
