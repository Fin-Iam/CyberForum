
#!/usr/bin/env python3
import os
import sys
from app import app, db, init_db
from create_admin import create_sample_admin

def setup_application():
    """Set up the application with database and sample admin"""
    print("Setting up CyberForum application...")
    
    # Initialize database
    print("Initializing database...")
    init_db()
    
    # Create sample admin account
    print("Creating sample admin account...")
    admin = create_sample_admin()
    
    print("\n" + "="*50)
    print("SETUP COMPLETE!")
    print("="*50)
    print("Your CyberForum application is ready to use.")
    print("\nSample Admin Account:")
    print(f"  Username: {admin.username}")
    print(f"  Role: {admin.role}")
    print(f"  PGP Fingerprint: {admin.pgp_fingerprint}")
    print("\nTo start the application, run: python main.py")
    print("Then visit: http://localhost:5000")
    print("\nIMPORTANT: Replace the sample admin account with real")
    print("PGP credentials before deploying to production!")
    print("="*50)

if __name__ == '__main__':
    setup_application()
