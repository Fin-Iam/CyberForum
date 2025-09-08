import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

# Set up logging for debugging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")

# Configure database
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///cyberforum.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the app with the extension
db.init_app(app)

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