#!/usr/bin/env python3
"""
Facial Recognition Attendance System - Startup Script

This script provides an easy way to start the application with proper setup checks.
It can run the combined server (API + Web) or separate servers if needed.

Usage:
    python start.py                # Run combined server (recommended)
    python start.py --separate     # Run API and web servers separately
    python start.py --setup-only   # Only run setup checks without starting server
"""

import os
import sys
import subprocess
import time
import argparse
from pathlib import Path

# Configuration
REQUIRED_PYTHON_VERSION = (3, 8)
DEFAULT_PORT = 5000
VENV_NAME = "venv"

class StartupManager:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.venv_path = self.project_root / VENV_NAME
        self.python_exe = self.venv_path / "Scripts" / "python.exe" if os.name == "nt" else self.venv_path / "bin" / "python"

    def print_header(self):
        print("=" * 60)
        print("🤖 FACIAL RECOGNITION ATTENDANCE SYSTEM")
        print("=" * 60)
        print()

    def print_step(self, step, message):
        print(f"📋 Step {step}: {message}")

    def print_success(self, message):
        print(f"✅ {message}")

    def print_warning(self, message):
        print(f"⚠️  {message}")

    def print_error(self, message):
        print(f"❌ {message}")

    def check_python_version(self):
        """Check if Python version meets requirements"""
        self.print_step(1, "Checking Python version...")
        version = sys.version_info
        if version >= REQUIRED_PYTHON_VERSION:
            self.print_success(f"Python {version.major}.{version.minor}.{version.micro} - OK")
            return True
        else:
            self.print_error(f"Python {REQUIRED_PYTHON_VERSION[0]}.{REQUIRED_PYTHON_VERSION[1]}+ required, found {version.major}.{version.minor}.{version.micro}")
            return False

    def check_virtual_environment(self):
        """Check if virtual environment exists and is activated"""
        self.print_step(2, "Checking virtual environment...")

        # Check if we're already in a virtual environment
        in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

        if in_venv:
            self.print_success("Running in virtual environment")
            return True

        # Check if venv directory exists
        if not self.venv_path.exists():
            self.print_warning(f"Virtual environment not found at {self.venv_path}")
            create_venv = input("Create virtual environment? (y/n): ").lower().strip()
            if create_venv == 'y':
                self.create_virtual_environment()
                return self.activate_virtual_environment()
            else:
                self.print_error("Virtual environment required. Run: python -m venv venv")
                return False
        else:
            self.print_warning("Virtual environment exists but not activated")
            activate = input("Activate virtual environment? (y/n): ").lower().strip()
            if activate == 'y':
                return self.activate_virtual_environment()
            else:
                self.print_error("Please activate virtual environment: venv\\Scripts\\activate (Windows) or source venv/bin/activate (Linux/Mac)")
                return False

    def create_virtual_environment(self):
        """Create virtual environment"""
        try:
            self.print_step("2a", "Creating virtual environment...")
            subprocess.run([sys.executable, "-m", "venv", str(self.venv_path)], check=True)
            self.print_success("Virtual environment created")
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to create virtual environment: {e}")
            return False
        return True

    def activate_virtual_environment(self):
        """Attempt to activate virtual environment"""
        try:
            if os.name == "nt":  # Windows
                activate_script = self.venv_path / "Scripts" / "activate.bat"
                if activate_script.exists():
                    self.print_warning("Please run: venv\\Scripts\\activate")
                    return False
            else:  # Linux/Mac
                activate_script = self.venv_path / "bin" / "activate"
                if activate_script.exists():
                    self.print_warning("Please run: source venv/bin/activate")
                    return False
        except Exception as e:
            self.print_error(f"Error with virtual environment: {e}")
            return False
        return False

    def install_dependencies(self):
        """Install Python dependencies"""
        self.print_step(3, "Installing dependencies...")

        requirements_file = self.project_root / "requirements.txt"
        if not requirements_file.exists():
            self.print_error("requirements.txt not found")
            return False

        try:
            # Use pip from virtual environment if available
            pip_cmd = [str(self.python_exe), "-m", "pip"] if self.python_exe.exists() else [sys.executable, "-m", "pip"]
            subprocess.run(pip_cmd + ["install", "-r", str(requirements_file)], check=True)
            self.print_success("Dependencies installed")
            return True
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to install dependencies: {e}")
            return False

    def setup_database(self):
        """Initialize database"""
        self.print_step(4, "Setting up database...")

        try:
            # Use Python from virtual environment if available
            python_cmd = str(self.python_exe) if self.python_exe.exists() else sys.executable

            # Try init_db.py first, then fallback to manual creation
            init_script = self.project_root / "init_db.py"
            if init_script.exists():
                subprocess.run([python_cmd, str(init_script)], check=True)
            else:
                # Manual database creation
                subprocess.run([
                    python_cmd, "-c",
                    "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
                ], check=True)

            self.print_success("Database initialized")
            return True
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to setup database: {e}")
            return False

    def check_database_connection(self):
        """Test database connection"""
        self.print_step(5, "Testing database connection...")

        try:
            python_cmd = str(self.python_exe) if self.python_exe.exists() else sys.executable
            result = subprocess.run([
                python_cmd, "-c",
                "from app import create_app; app = create_app(); app.app_context().push(); print('Database OK')"
            ], capture_output=True, text=True, check=True)

            if "Database OK" in result.stdout:
                self.print_success("Database connection successful")
                return True
            else:
                self.print_error("Database connection failed")
                return False
        except subprocess.CalledProcessError as e:
            self.print_error(f"Database test failed: {e}")
            return False

    def start_combined_server(self):
        """Start the combined API + Web server"""
        self.print_step(6, "Starting server...")

        try:
            python_cmd = str(self.python_exe) if self.python_exe.exists() else sys.executable

            print()
            print("🚀 Starting Facial Recognition Attendance System")
            print(f"📍 Web Interface: http://localhost:{DEFAULT_PORT}")
            print(f"🔗 API Endpoints: http://localhost:{DEFAULT_PORT}/api/*")
            print()
            print("Default Admin Credentials:")
            print("  Username: admin")
            print("  Password: admin123")
            print()
            print("Press Ctrl+C to stop the server")
            print("-" * 50)

            # Start the server
            subprocess.run([python_cmd, "app.py"])

        except KeyboardInterrupt:
            print()
            self.print_success("Server stopped")
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to start server: {e}")

    def start_separate_servers(self):
        """Start API and web servers separately"""
        self.print_step(6, "Starting separate servers...")

        try:
            import threading
            import time

            def start_api_server():
                python_cmd = str(self.python_exe) if self.python_exe.exists() else sys.executable
                print("🔧 Starting API server on port 5000...")
                subprocess.run([python_cmd, "app.py"])

            def start_web_server():
                python_cmd = str(self.python_exe) if self.python_exe.exists() else sys.executable
                time.sleep(2)  # Wait for API server to start
                print("🌐 Starting web server on port 8000...")
                subprocess.run([python_cmd, "frontend.py"])

            # Start API server in background
            api_thread = threading.Thread(target=start_api_server, daemon=True)
            api_thread.start()

            # Start web server in foreground
            start_web_server()

        except KeyboardInterrupt:
            print()
            self.print_success("Servers stopped")
        except Exception as e:
            self.print_error(f"Failed to start servers: {e}")

    def run_setup_only(self):
        """Run only setup checks without starting server"""
        print("🔧 Running setup checks only...")
        print()

        checks = [
            self.check_python_version,
            self.check_virtual_environment,
            self.install_dependencies,
            self.setup_database,
            self.check_database_connection
        ]

        all_passed = True
        for check in checks:
            if not check():
                all_passed = False
                break

        if all_passed:
            print()
            self.print_success("All setup checks passed!")
            print()
            print("To start the server, run:")
            print("  python start.py")
            print()
            print("Or for separate servers:")
            print("  python start.py --separate")
        else:
            print()
            self.print_error("Setup checks failed. Please fix the issues above.")

    def run(self, separate_servers=False, setup_only=False):
        """Main startup routine"""
        self.print_header()

        if setup_only:
            self.run_setup_only()
            return

        # Run all checks
        checks = [
            self.check_python_version,
            self.check_virtual_environment,
            self.install_dependencies,
            self.setup_database,
            self.check_database_connection
        ]

        all_passed = True
        for check in checks:
            if not check():
                all_passed = False
                break

        if not all_passed:
            self.print_error("Setup failed. Cannot start server.")
            return

        # Start server(s)
        if separate_servers:
            self.start_separate_servers()
        else:
            self.start_combined_server()


def main():
    parser = argparse.ArgumentParser(description="Start Facial Recognition Attendance System")
    parser.add_argument("--separate", action="store_true",
                       help="Run API and web servers separately")
    parser.add_argument("--setup-only", action="store_true",
                       help="Run setup checks without starting server")

    args = parser.parse_args()

    if args.setup_only and args.separate:
        print("❌ Cannot use --setup-only with --separate")
        sys.exit(1)

    manager = StartupManager()
    manager.run(separate_servers=args.separate, setup_only=args.setup_only)


if __name__ == "__main__":
    main()