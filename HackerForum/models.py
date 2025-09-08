from app import db
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

class User(db.Model):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    pgp_fingerprint = Column(String(40), unique=True, nullable=False)  # PGP key fingerprint
    pgp_public_key = Column(Text, nullable=False)  # Full PGP public key
    username = Column(String(50), unique=True, nullable=False)
    role = Column(String(20), default='user')  # 'admin', 'moderator', 'user'
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relationships
    posts = relationship('Post', foreign_keys='Post.author_id', back_populates='author', cascade='all, delete-orphan')
    chat_messages = relationship('ChatMessage', back_populates='author', cascade='all, delete-orphan')

class Room(db.Model):
    __tablename__ = 'rooms'

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    room_type = Column(String(20), default='general')  # 'forum', 'chat', 'mixed'
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)

    # Relationships
    posts = relationship('Post', back_populates='room', cascade='all, delete-orphan')
    chat_messages = relationship('ChatMessage', back_populates='room', cascade='all, delete-orphan')

class Post(db.Model):
    __tablename__ = 'posts'

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    room_id = Column(Integer, ForeignKey('rooms.id'), nullable=False)
    parent_id = Column(Integer, ForeignKey('posts.id'), nullable=True)  # For threading
    is_pinned = Column(Boolean, default=False)  # For admin/mod pinning
    pinned_by_id = Column(Integer, ForeignKey('users.id'), nullable=True)  # Who pinned it
    pinned_at = Column(DateTime, default=datetime.utcnow)  # When it was pinned
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

    # Relationships
    author = relationship('User', foreign_keys=[author_id], back_populates='posts')
    room = relationship('Room', back_populates='posts')
    parent = relationship('Post', remote_side=[id], backref='replies')
    pinned_by = relationship('User', foreign_keys=[pinned_by_id])

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'

    id = Column(Integer, primary_key=True)
    content = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    room_id = Column(Integer, ForeignKey('rooms.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)

    # Relationships
    author = relationship('User', back_populates='chat_messages')
    room = relationship('Room', back_populates='chat_messages')

class CaptchaChallenge(db.Model):
    __tablename__ = 'captcha_challenges'

    id = Column(Integer, primary_key=True)
    challenge_id = Column(String(32), unique=True, nullable=False)
    solution = Column(String(10), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_solved = Column(Boolean, default=False)