# Overview

CyberForum is a secure, hacker-themed forum application built with Flask that combines traditional threaded forum discussions with real-time chat functionality. The application uses PGP (Pretty Good Privacy) cryptographic authentication as its primary security mechanism, requiring users to authenticate using their PGP keys and signatures instead of traditional usernames and passwords. The platform features a cyberpunk aesthetic with terminal-style interfaces and provides separate spaces for both persistent forum posts and ephemeral chat messages within themed discussion rooms.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
The frontend uses a server-side rendered template system with Jinja2 templates and Bootstrap 5 for responsive design. The UI implements a dark cyberpunk theme with custom CSS that includes matrix-style background effects, terminal window aesthetics, and green/blue color schemes reminiscent of hacker culture. The interface is built with a mobile-first approach using Bootstrap's grid system.

## Backend Architecture
The application follows a modular Flask architecture with clear separation of concerns:

- **Application Factory Pattern**: The main Flask app is configured in `app.py` with proper database initialization
- **Route Handlers**: All HTTP endpoints are centralized in `routes.py` for better organization
- **Authentication System**: Custom PGP-based authentication implemented in `auth.py` using the python-gnupg library
- **Data Models**: SQLAlchemy ORM models defined in `models.py` with proper relationships
- **Security Components**: CAPTCHA generation system implemented in `captcha_generator.py` for additional security

## Data Storage Solutions
The system uses PostgreSQL as the primary database with SQLAlchemy as the ORM layer. The database schema includes:

- **Users Table**: Stores PGP fingerprints, public keys, and usernames
- **Rooms Table**: Contains discussion room information with support for different room types
- **Posts Table**: Handles threaded forum posts with parent-child relationships
- **Chat Messages Table**: Manages real-time chat messages within rooms
- **CAPTCHA Challenges Table**: Temporary storage for CAPTCHA verification

The database configuration includes connection pooling and health checks for production reliability.

## Authentication and Authorization
The system implements a unique PGP-based authentication mechanism:

- **No Traditional Passwords**: Users authenticate by signing messages with their PGP private keys
- **Public Key Storage**: User public keys are stored in the database for signature verification
- **Session Management**: Flask sessions are used to maintain authenticated state
- **Signature Verification**: Real-time verification of PGP signatures against stored public keys
- **CAPTCHA Protection**: Additional security layer to prevent automated attacks

This approach provides strong cryptographic authentication while maintaining user privacy and security.

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework for Python
- **SQLAlchemy/Flask-SQLAlchemy**: Object-relational mapping and database abstraction
- **python-gnupg**: PGP cryptographic operations for authentication
- **Pillow (PIL)**: Image generation for CAPTCHA challenges

## Frontend Dependencies
- **Bootstrap 5**: CSS framework for responsive design and UI components
- **Font Awesome**: Icon library for enhanced visual elements

## Database Integration
- **PostgreSQL**: Primary database server (configured via DATABASE_URL environment variable)
- **psycopg2**: PostgreSQL adapter for Python (implied by SQLAlchemy usage)

## Development and Deployment
- **Gunicorn**: WSGI HTTP server for production deployment (implied by Flask structure)
- **Environment Variables**: Configuration management for database URLs and session secrets

The application is designed to run in containerized environments with external PostgreSQL databases, making it suitable for cloud deployment platforms.