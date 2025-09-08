import gnupg
import os
import tempfile
from functools import wraps
from flask import session, request, redirect, url_for, flash
from models import User
from app import db

class PGPAuthenticator:
    def __init__(self):
        self.gpg = gnupg.GPG()
    
    def verify_pgp_signature(self, message, signature, public_key):
        """Verify a PGP signature against a message and public key"""
        try:
            # Import the public key
            import_result = self.gpg.import_keys(public_key)
            if not import_result.fingerprints:
                return False, "Invalid public key"
            
            fingerprint = import_result.fingerprints[0]
            
            # Verify the signature - create a temporary file for verification
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', delete=False) as msg_file:
                msg_file.write(message)
                msg_file.flush()
                
                with tempfile.NamedTemporaryFile(mode='w', suffix='.sig', delete=False) as sig_file:
                    sig_file.write(signature)
                    sig_file.flush()
                    
                    verified = self.gpg.verify_file(sig_file.name, msg_file.name)
            
            # Clean up temp files
            import os
            os.unlink(msg_file.name)
            os.unlink(sig_file.name)
            
            if verified and verified.fingerprint == fingerprint:
                return True, fingerprint
            else:
                return False, "Signature verification failed"
                
        except Exception as e:
            return False, f"PGP verification error: {str(e)}"
    
    def extract_fingerprint(self, public_key):
        """Extract fingerprint from a PGP public key"""
        try:
            import_result = self.gpg.import_keys(public_key)
            if import_result.fingerprints:
                return import_result.fingerprints[0]
            return None
        except Exception:
            return None
    
    def get_key_info(self, public_key):
        """Extract key information including username"""
        try:
            import_result = self.gpg.import_keys(public_key)
            if import_result.fingerprints:
                fingerprint = import_result.fingerprints[0]
                keys = self.gpg.list_keys()
                for key in keys:
                    if key['fingerprint'] == fingerprint:
                        # Extract username from uid
                        if key['uids']:
                            uid = key['uids'][0]
                            # Extract name from UID format "Name <email>"
                            if '<' in uid:
                                username = uid.split('<')[0].strip()
                            else:
                                username = uid.strip()
                            return fingerprint, username
                return fingerprint, f"user_{fingerprint[:8]}"
            return None, None
        except Exception:
            return None, None

def login_required(f):
    """Decorator to require PGP authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get the current authenticated user"""
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

def is_admin(user=None):
    """Check if user is admin"""
    if user is None:
        user = get_current_user()
    return user and user.role == 'admin'

def is_moderator_or_admin(user=None):
    """Check if user is moderator or admin"""
    if user is None:
        user = get_current_user()
    return user and user.role in ['admin', 'moderator']

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_admin():
            flash('Admin privileges required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def moderator_required(f):
    """Decorator to require moderator or admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_moderator_or_admin():
            flash('Moderator privileges required.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

def authenticate_user(public_key, signed_message, signature):
    """Authenticate a user with PGP signature"""
    auth = PGPAuthenticator()
    
    # Verify the signature
    is_valid, result = auth.verify_pgp_signature(signed_message, signature, public_key)
    
    if not is_valid:
        return False, result
    
    fingerprint = result
    
    # Check if user exists
    user = User.query.filter_by(pgp_fingerprint=fingerprint).first()
    
    if not user:
        # Create new user
        _, username = auth.get_key_info(public_key)
        if not username:
            username = f"user_{fingerprint[:8]}"
        
        # Create new user with proper constructor
        user = User(
            pgp_fingerprint=fingerprint,
            pgp_public_key=public_key,
            username=username
        )
        db.session.add(user)
        db.session.commit()
    
    # Log in the user
    session['user_id'] = user.id
    session['username'] = user.username
    session['pgp_fingerprint'] = user.pgp_fingerprint
    
    return True, user
