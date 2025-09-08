from flask import render_template, request, redirect, url_for, flash, session, jsonify
from app import app, db
from models import User, Room, Post, ChatMessage
from auth import login_required, get_current_user, authenticate_user, moderator_required, is_moderator_or_admin
from captcha_generator import CaptchaGenerator
from datetime import datetime
import logging

# Initialize CAPTCHA generator
captcha_gen = CaptchaGenerator()

@app.route('/')
def index():
    """Main page showing all rooms and recent activity"""
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for('login'))
    rooms = Room.query.filter_by(is_active=True).all()
    recent_posts = Post.query.filter_by(is_deleted=False).order_by(Post.created_at.desc()).limit(10).all()

    return render_template('index.html', rooms=rooms, recent_posts=recent_posts, current_user=current_user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """PGP-based login page"""
    if request.method == 'POST':
        public_key = request.form.get('public_key', '').strip()
        signed_message = request.form.get('signed_message', '').strip()
        signature = request.form.get('signature', '').strip()
        captcha_id = request.form.get('captcha_id')
        captcha_answer = request.form.get('captcha_answer', '').strip()

        # Verify CAPTCHA first
        if not captcha_gen.verify_captcha(captcha_id, captcha_answer):
            flash('Invalid CAPTCHA. Please try again.', 'error')
            return redirect(url_for('login'))

        # Validate required fields
        if not all([public_key, signed_message, signature]):
            flash('All fields are required for PGP authentication.', 'error')
            return redirect(url_for('login'))

        # Authenticate user
        success, result = authenticate_user(public_key, signed_message, signature)

        if success:
            user = result
            flash(f'Welcome, {user.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash(f'Authentication failed: {result}', 'error')
            return redirect(url_for('login'))

    # Generate CAPTCHA for GET request
    try:
        captcha_id, captcha_image = captcha_gen.generate_captcha()
    except:
        captcha_id, captcha_image = "default", ""

    return render_template('login.html', captcha_id=captcha_id, captcha_image=captcha_image)

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/room/<int:room_id>')
def room(room_id):
    """Display a specific room with forum posts and chat"""
    room = Room.query.get_or_404(room_id)
    current_user = get_current_user()

    # Get forum posts (top-level posts only) - pinned posts first
    pinned_posts = Post.query.filter_by(
        room_id=room_id,
        parent_id=None,
        is_deleted=False,
        is_pinned=True
    ).order_by(Post.pinned_at.desc()).all()

    regular_posts = Post.query.filter_by(
        room_id=room_id,
        parent_id=None,
        is_deleted=False,
        is_pinned=False
    ).order_by(Post.created_at.desc()).all()

    # Combine pinned and regular posts
    forum_posts = pinned_posts + regular_posts

    # Get recent chat messages
    chat_messages = ChatMessage.query.filter_by(
        room_id=room_id,
        is_deleted=False
    ).order_by(ChatMessage.created_at.desc()).limit(50).all()
    chat_messages.reverse()  # Show oldest first

    return render_template('room.html', room=room, forum_posts=forum_posts, 
                         chat_messages=chat_messages, current_user=current_user)

@app.route('/room/<int:room_id>/post', methods=['POST'])
@login_required
def create_post(room_id):
    """Create a new forum post"""
    room = Room.query.get_or_404(room_id)
    current_user = get_current_user()

    title = request.form.get('title', '').strip()
    content = request.form.get('content', '').strip()
    captcha_id = request.form.get('captcha_id')
    captcha_answer = request.form.get('captcha_answer', '').strip()

    # Verify CAPTCHA
    if not captcha_gen.verify_captcha(captcha_id, captcha_answer):
        flash('Invalid CAPTCHA. Please try again.', 'error')
        return redirect(url_for('room', room_id=room_id))

    if not title or not content:
        flash('Title and content are required.', 'error')
        return redirect(url_for('room', room_id=room_id))

    post = Post()
    post.title = title
    post.content = content
    post.author_id = current_user.id
    post.room_id = room_id

    db.session.add(post)
    db.session.commit()

    flash('Post created successfully!', 'success')
    return redirect(url_for('room', room_id=room_id))

@app.route('/post/<int:post_id>')
def view_post(post_id):
    """View a specific post with its threaded replies"""
    post = Post.query.get_or_404(post_id)
    current_user = get_current_user()

    # Get all replies in a threaded structure
    def get_threaded_replies(parent_id, depth=0, max_depth=10):
        if depth > max_depth:
            return []

        replies = Post.query.filter_by(
            parent_id=parent_id,
            is_deleted=False
        ).order_by(Post.created_at.asc()).all()

        threaded = []
        for reply in replies:
            reply.depth = depth
            reply.children = get_threaded_replies(reply.id, depth + 1, max_depth)
            threaded.append(reply)

        return threaded

    post.replies = get_threaded_replies(post.id)

    return render_template('post.html', post=post, current_user=current_user)

@app.route('/post/<int:post_id>/reply', methods=['POST'])
@login_required
def reply_to_post(post_id):
    """Reply to a forum post"""
    parent_post = Post.query.get_or_404(post_id)
    current_user = get_current_user()

    content = request.form.get('content', '').strip()
    captcha_id = request.form.get('captcha_id')
    captcha_answer = request.form.get('captcha_answer', '').strip()

    # Verify CAPTCHA
    if not captcha_gen.verify_captcha(captcha_id, captcha_answer):
        flash('Invalid CAPTCHA. Please try again.', 'error')
        return redirect(url_for('view_post', post_id=post_id))

    if not content:
        flash('Reply content is required.', 'error')
        return redirect(url_for('view_post', post_id=post_id))

    reply = Post()
    reply.title = f"Re: {parent_post.title}"
    reply.content = content
    reply.author_id = current_user.id
    reply.room_id = parent_post.room_id
    reply.parent_id = post_id

    db.session.add(reply)
    db.session.commit()

    flash('Reply posted successfully!', 'success')
    return redirect(url_for('view_post', post_id=post_id))

@app.route('/room/<int:room_id>/chat', methods=['POST'])
@login_required
def send_chat_message(room_id):
    """Send a chat message to a room"""
    room = Room.query.get_or_404(room_id)
    current_user = get_current_user()

    content = request.form.get('message', '').strip()
    captcha_id = request.form.get('captcha_id')
    captcha_answer = request.form.get('captcha_answer', '').strip()

    # Verify CAPTCHA
    if not captcha_gen.verify_captcha(captcha_id, captcha_answer):
        flash('Invalid CAPTCHA. Please try again.', 'error')
        return redirect(url_for('room', room_id=room_id))

    if not content:
        flash('Message content is required.', 'error')
        return redirect(url_for('room', room_id=room_id))

    message = ChatMessage()
    message.content = content
    message.author_id = current_user.id
    message.room_id = room_id

    db.session.add(message)
    db.session.commit()

    flash('Message sent!', 'success')
    return redirect(url_for('room', room_id=room_id))

@app.route('/create_room', methods=['GET', 'POST'])
@login_required
def create_room():
    """Create a new room (admin functionality)"""
    current_user = get_current_user()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        room_type = request.form.get('room_type', 'general')

        if not name:
            flash('Room name is required.', 'error')
            return redirect(url_for('create_room'))

        # Check if room name already exists
        existing_room = Room.query.filter_by(name=name).first()
        if existing_room:
            flash('A room with this name already exists.', 'error')
            return redirect(url_for('create_room'))

        room = Room()
        room.name = name
        room.description = description
        room.room_type = room_type

        db.session.add(room)
        db.session.commit()

        flash(f'Room "{name}" created successfully!', 'success')
        return redirect(url_for('room', room_id=room.id))

    return render_template('create_room.html', current_user=current_user)

@app.route('/captcha')
def get_captcha():
    """Generate a new CAPTCHA challenge"""
    captcha_id, captcha_image = captcha_gen.generate_captcha()
    return jsonify({
        'captcha_id': captcha_id,
        'captcha_image': captcha_image
    })

@app.route('/test-login-admin')
def test_login_admin():
    """Test route to login as admin - REMOVE IN PRODUCTION"""
    admin_user = User.query.filter_by(username='admin').first()
    if admin_user:
        session['user_id'] = admin_user.id
        session['username'] = admin_user.username
        session['pgp_fingerprint'] = admin_user.pgp_fingerprint
        flash(f'Logged in as test admin: {admin_user.username}', 'success')
        return redirect(url_for('index'))
    else:
        flash('Test admin user not found. Run create_admin.py first.', 'error')
        return redirect(url_for('login'))

# Cleanup function for CAPTCHA challenges
def cleanup_captcha():
    """Clean up old CAPTCHA challenges"""
    try:
        captcha_gen.cleanup_expired_challenges()
    except Exception as e:
        print(f"Error cleaning up CAPTCHA: {e}")

@app.route('/post/<int:post_id>/pin', methods=['POST'])
@login_required
@moderator_required
def pin_post(post_id):
    """Pin a post (moderator/admin only)"""
    post = Post.query.get_or_404(post_id)
    current_user = get_current_user()

    if post.is_pinned:
        flash('Post is already pinned.', 'info')
    else:
        post.is_pinned = True
        post.pinned_by_id = current_user.id
        post.pinned_at = datetime.utcnow()
        db.session.commit()
        flash(f'Post "{post.title}" has been pinned!', 'success')

    return redirect(url_for('view_post', post_id=post_id))

@app.route('/post/<int:post_id>/unpin', methods=['POST'])
@login_required
@moderator_required
def unpin_post(post_id):
    """Unpin a post (moderator/admin only)"""
    post = Post.query.get_or_404(post_id)

    if not post.is_pinned:
        flash('Post is not pinned.', 'info')
    else:
        post.is_pinned = False
        post.pinned_by_id = None
        post.pinned_at = None
        db.session.commit()
        flash(f'Post "{post.title}" has been unpinned.', 'success')

    return redirect(url_for('view_post', post_id=post_id))