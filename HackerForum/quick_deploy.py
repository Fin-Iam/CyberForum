
#!/usr/bin/env python3
"""
Quick deployment script for CyberForum on Replit
Sets up the database and starts the application
"""

import os
import subprocess
import sys
from pathlib import Path

def log(message):
    print(f"[DEPLOY] {message}")

def run_command(cmd):
    """Run a shell command"""
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        log(f"Command failed: {cmd}")
        log(f"Error: {e}")
        return False

def setup_environment():
    """Setup environment variables"""
    log("Setting up environment...")
    
    # Set database URL for SQLite (simpler for testing)
    os.environ['DATABASE_URL'] = 'sqlite:///cyberforum.db'
    
    # Update app.py to use SQLite
    app_content = '''
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Database configuration
database_url = os.environ.get('DATABASE_URL', 'sqlite:///cyberforum.db')
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'

# Initialize database
db = SQLAlchemy(app)

def init_db():
    """Initialize database and create default data"""
    with app.app_context():
        try:
            # Import models to ensure tables are created
            import models  # noqa: F401
            db.create_all()
            
            # Create default rooms
            from models import Room
            default_rooms = [
                {'name': 'General', 'description': 'General discussion and chat', 'room_type': 'mixed'},
                {'name': 'News', 'description': 'News and current events', 'room_type': 'mixed'},
                {'name': 'Technology', 'description': 'Technology discussions', 'room_type': 'mixed'},
                {'name': 'Security', 'description': 'Information security and privacy', 'room_type': 'mixed'},
            ]
            
            for room_data in default_rooms:
                if not Room.query.filter_by(name=room_data['name']).first():
                    room = Room()
                    room.name = room_data['name']
                    room.description = room_data['description']
                    room.room_type = room_data['room_type']
                    db.session.add(room)
            
            db.session.commit()
            print("Database initialized successfully!")
            
        except Exception as e:
            db.session.rollback()
            print(f"Error initializing database: {e}")

# Initialize database on import
init_db()
'''
    
    with open('app.py', 'w') as f:
        f.write(app_content)
    
    log("Environment setup complete!")

def create_admin():
    """Create admin user"""
    log("Creating admin user...")
    
    try:
        run_command("python create_admin.py")
        log("Admin user created successfully!")
        return True
    except:
        log("Failed to create admin user")
        return False

def start_application():
    """Start the application"""
    log("Starting CyberForum...")
    
    print("\n" + "="*60)
    print("🚀 CYBERFORUM READY! 🚀")
    print("="*60)
    print("🌐 Access your forum at the Replit URL")
    print("👤 Test admin login: /test-login-admin") 
    print("🔐 Forum is ready for PGP authentication")
    print("="*60)
    
    # Start the main application
    os.system("python main.py")

def main():
    """Main deployment function"""
    log("Starting CyberForum deployment on Replit...")
    
    try:
        setup_environment()
        create_admin()
        start_application()
        
    except KeyboardInterrupt:
        log("Deployment stopped by user")
    except Exception as e:
        log(f"Deployment failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
