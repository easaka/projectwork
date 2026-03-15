# Facial Recognition Attendance System

A comprehensive facial recognition-based examination attendance tracking system with both backend API and web frontend.

## 🚀 Features

### Backend API
- **Authentication Module**: JWT-based admin authentication
- **Student Registration**: Secure enrollment with multi-angle facial image capture
- **Attendance Tracking**: Real-time identity verification during examinations
- **Admin Dashboard**: Comprehensive API for managing students, sessions, and reports
- **Face Recognition**: Advanced facial recognition using computer vision

### Web Frontend
- **Admin Login**: Secure authentication interface
- **Student Registration**: Camera-based facial data capture
- **Live Verification**: Real-time attendance verification during exams
- **Dashboard**: Statistics and session management
- **Attendance Logs**: Detailed attendance records and reports

## 📋 Prerequisites

- **Python 3.8+**
- **SQLite** (default) or PostgreSQL/MySQL
- **Web browser** with camera support (Chrome, Firefox, Safari)
- **Git** for cloning the repository

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd facial-recognition-attendance
```

### 2. Backend Setup

#### Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

#### Initialize Database
```bash
# Create all database tables
python init_db.py

# Or manually:
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

### 3. Default Admin Account
The system creates a default admin account on first run:
- **Username**: `admin`
- **Password**: `admin123`
- **⚠️ Change this password in production!**

## 🚀 Running the System

### Quick Start (Recommended)
Use the automated startup script that handles all setup and launches the system:

```bash
# First time setup and start
python start.py

# Or run setup checks only
python start.py --setup-only

# For separate servers (advanced)
python start.py --separate
```

The startup script will:
- ✅ Check Python version compatibility
- ✅ Create/activate virtual environment
- ✅ Install all dependencies
- ✅ Initialize database
- ✅ Test database connection
- ✅ Start the server

**Access Points:**
- **Web Interface**: `http://localhost:5000`
- **API Endpoints**: `http://localhost:5000/api/*`

### Manual Setup (Alternative)
If you prefer manual control:

#### 1. Setup Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py
```

#### 2. Start Combined Server
```bash
python app.py
```

#### 3. Separate Servers (Advanced)
```bash
# Terminal 1: API Server
python app.py

# Terminal 2: Web Server (demo)
python frontend.py
```

## 🧪 Testing the Live System

### 1. Access the Application
Open your browser and go to: `http://localhost:5000`

### 2. Login as Admin
- **Username**: `admin`
- **Password**: `admin123`
- Click "Sign in"

### 3. Register a Student
1. Navigate to "Register Student" from the sidebar
2. Fill in student details (Name, Index Number, Programme, Level)
3. Allow camera permissions
4. Capture at least 2 face images from different angles
5. Click "Save Student"

### 4. Test Live Verification
1. Go to "Live Verification" from the sidebar
2. Select an exam session (or create one via API)
3. Allow camera permissions
4. Capture a live image of the registered student
5. Click "Verify Student" to test facial recognition

### 5. View Dashboard & Logs
- Check the dashboard for updated statistics
- View attendance logs to see verification records

## 📡 API Endpoints

### Authentication
- `POST /api/auth/login` - Admin login
- `POST /api/auth/refresh` - Refresh JWT token

### Student Management
- `POST /api/students/register` - Register new student with facial data
- `GET /api/students/<student_id>` - Get student details
- `GET /api/students` - List all students
- `PUT /api/students/<student_id>` - Update student info
- `POST /api/students/<student_id>/deactivate` - Deactivate student

### Attendance Tracking
- `POST /api/attendance/verify` - Verify identity and record attendance
- `GET /api/attendance/session/<session_id>` - Get attendance for a session
- `GET /api/attendance/student/<student_id>` - Get student attendance history

### Admin Dashboard
- `GET /api/admin/stats` - System statistics
- `POST /api/admin/sessions` - Create examination session
- `GET /api/admin/sessions` - List all sessions
- `GET /api/admin/sessions/<session_id>` - Get session details
- `GET /api/admin/reports/attendance` - Generate attendance reports

## 🏗️ Project Structure

```
facial-recognition-attendance/
├── app.py                 # Main Flask application (Backend API)
├── frontend.py            # Web frontend server
├── config.py             # Configuration management
├── init_db.py            # Database initialization
├── models/               # Database models
│   ├── admin.py
│   ├── student.py
│   ├── attendance.py
│   └── __init__.py
├── api/                  # API route blueprints
│   ├── auth.py
│   ├── students.py
│   ├── attendance.py
│   ├── admin.py
│   └── __init__.py
├── services/             # Business logic services
│   ├── admin_service.py
│   ├── student_service.py
│   ├── attendance_service.py
│   └── __init__.py
├── utils/                # Utility modules
│   ├── face_recognition_engine.py
│   ├── encryption.py
│   ├── logger.py
│   └── __init__.py
├── web/                  # Web frontend routes
│   ├── routes.py
│   └── __init__.py
├── templates/            # HTML templates
│   ├── layout.html
│   ├── auth/
│   ├── dashboard/
│   ├── students/
│   ├── exams/
│   └── attendance/
├── static/               # Static assets (CSS, JS, images)
├── tests/                # Test suite
├── requirements.txt      # Python dependencies
├── .env.example          # Environment configuration template
└── README.md            # This file
```

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-here

# Database Configuration
DATABASE_URL=sqlite:///attendance.db

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_EXPIRE_HOURS=1
JWT_REFRESH_TOKEN_EXPIRE_DAYS=30

# Server Configuration
HOST=localhost
PORT=5000
DEBUG=True
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Camera Not Working
- Ensure HTTPS in production (camera requires secure context)
- Check browser camera permissions
- Try different browsers (Chrome recommended)

#### 2. Database Errors
```bash
# Reset database
python init_db.py
```

#### 3. Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

#### 4. Port Already in Use
```bash
# Kill process using port 5000
# Windows: netstat -ano | findstr :5000
# Linux/Mac: lsof -ti:5000 | xargs kill -9

# Or change port in config
```

#### 5. Face Recognition Not Working
- Ensure OpenCV and face-recognition libraries are installed
- Check camera quality and lighting
- Ensure multiple face angles are captured during registration

### Development Tips

#### Running Tests
```bash
python -m pytest tests/
```

#### API Testing with curl
```bash
# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Get stats
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:5000/api/admin/stats
```

#### Database Management
```bash
# Access SQLite database
sqlite3 attendance.db

# View tables
.schema

# Query data
SELECT * FROM students;
```

## 🔒 Security Features

- JWT-based authentication with refresh tokens
- Encrypted biometric data storage
- Role-based access control (Admin, Invigilator)
- Secure password hashing (Werkzeug)
- Input validation and sanitization
- CORS protection
- SQL injection prevention

## 📈 Performance Considerations

- Face recognition processing may be CPU intensive
- Consider using GPU acceleration for better performance
- Implement caching for frequently accessed data
- Use database indexing for large datasets

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Check the troubleshooting section above
- Review the API documentation
- Open an issue on GitHub

---

**Happy coding! 🎉**
