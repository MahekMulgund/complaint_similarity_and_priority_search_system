"""
Authentication Routes (Member 1 - Ayeesha)
Manages user registration, secure authentication, and session handling.
"""
from urllib.parse import urlparse
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db, User

auth_bp = Blueprint('auth', __name__)


def is_safe_redirect_url(target):
    """Ensures redirect target URL is safe and relative to avoid open-redirect exploits."""
    if not target:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(target)
    # Target must either have matching scheme & netloc or be a relative path
    return (test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc) or (
        not test_url.netloc and target.startswith('/') and not target.startswith('//')
    )


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Handles user registration.
    Enforces role='user' only, Werkzeug password hashing, and duplicate email prevention.
    """
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'staff':
            return redirect(url_for('admin.complaint_list'))
        return redirect(url_for('user.dashboard'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # 1. Validation: Required fields
        if not full_name or not email or not password or not confirm_password:
            flash('All fields are required. Please fill in the complete form.', 'danger')
            return render_template('auth/register.html', full_name=full_name, email=email)

        # 2. Validation: Email format check
        if '@' not in email or '.' not in email.split('@')[-1]:
            flash('Please enter a valid email address.', 'danger')
            return render_template('auth/register.html', full_name=full_name, email=email)

        # 3. Validation: Password length
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('auth/register.html', full_name=full_name, email=email)

        # 4. Validation: Password confirmation match
        if password != confirm_password:
            flash('Passwords do not match. Please verify and re-enter.', 'danger')
            return render_template('auth/register.html', full_name=full_name, email=email)

        # 5. Validation: Duplicate email prevention
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email address already exists. Please sign in.', 'warning')
            return render_template('auth/register.html', full_name=full_name, email=email)

        try:
            # Create user strictly with role 'user'
            new_user = User(
                full_name=full_name,
                email=email,
                role='user',
                is_active=True
            )
            # Secure password hashing via Werkzeug method on User model
            new_user.set_password(password)

            db.session.add(new_user)
            db.session.commit()

            flash('Account created successfully! You may now sign in.', 'success')
            return redirect(url_for('auth.login'))

        except Exception as e:
            db.session.rollback()
            flash('An unexpected error occurred during registration. Please try again.', 'danger')
            return render_template('auth/register.html', full_name=full_name, email=email)

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handles user, admin, and staff login.
    Verifies Werkzeug hash and establishes Flask-Login session.
    """
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'staff':
            return redirect(url_for('admin.complaint_list'))
        return redirect(url_for('user.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        # 1. Validation: Required fields
        if not email or not password:
            flash('Please provide both your email address and password.', 'danger')
            return render_template('auth/login.html', email=email)

        # 2. Query user by email
        user = User.query.filter_by(email=email).first()

        # 3. Verify existence and password hash
        if not user or not user.check_password(password):
            flash('Invalid email or password. Please verify your credentials and try again.', 'danger')
            return render_template('auth/login.html', email=email)

        # 4. Check active account status
        if not user.is_active:
            flash('This account is currently deactivated. Please contact an administrator.', 'danger')
            return render_template('auth/login.html', email=email)

        # 5. Establish session via Flask-Login
        login_user(user, remember=remember)

        flash(f'Welcome back, {user.full_name}!', 'success')

        # 6. Safe redirect handling
        next_page = request.args.get('next')
        if next_page and is_safe_redirect_url(next_page):
            return redirect(next_page)

        # Role-based default redirect
        if user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif user.role == 'staff':
            return redirect(url_for('admin.complaint_list'))
        return redirect(url_for('user.dashboard'))

    return render_template('auth/login.html')


@auth_bp.route('/logout')
@login_required
def logout():
    """Terminates the authenticated user session."""
    logout_user()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('auth.login'))
