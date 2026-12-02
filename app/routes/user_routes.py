"""
User Routes - Module 1 (Member 1 - Ayeesha)
Responsibilities:
- User dashboard (complaint list, summary metrics, empty-state)
- Complaint intake submission & validation
- Complaint ownership association
- Pipeline trigger invocation
- Detailed complaint inspection
- Track complaint lifecycle history (from complaint_history)
"""
from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from app.models import db, Complaint, Category, ComplaintHistory
from app.services.pipeline import process_complaint_pipeline

user_bp = Blueprint('user', __name__)


@user_bp.route('/dashboard')
@login_required
def dashboard():
    """
    User dashboard showing complaints submitted exclusively by the logged-in user.
    Ordered newest first, with summary counts and graceful empty-state handling.
    """
    user_complaints = Complaint.query.filter_by(
        user_id=current_user.user_id
    ).order_by(Complaint.created_at.desc()).all()

    # Calculate summary metrics for the user
    total_count = len(user_complaints)
    open_count = sum(1 for c in user_complaints if c.resolution_status in ['Open', 'Assigned', 'In Progress'])
    resolved_count = sum(1 for c in user_complaints if c.resolution_status in ['Resolved', 'Closed'])

    stats = {
        'total': total_count,
        'open': open_count,
        'resolved': resolved_count
    }

    return render_template('user/dashboard.html', complaints=user_complaints, stats=stats)


@user_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit_complaint():
    """
    Handles complaint submission.
    Validates required fields, associates complaint with logged-in user,
    saves record in MySQL, and triggers the automated processing pipeline.
    """
    categories = Category.query.order_by(Category.category_name.asc()).all()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category_id_str = request.form.get('category_id', '').strip()
        location = request.form.get('location', '').strip()
        severity_str = request.form.get('severity', '').strip()
        affected_users_str = request.form.get('affected_users', '1').strip()

        # 1. Validation: Required fields check
        if not title or not description or not category_id_str or not location or not severity_str:
            flash('All required fields must be filled out.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 2. Validation: Title length
        if len(title) < 5 or len(title) > 150:
            flash('Title must be between 5 and 150 characters long.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 3. Validation: Description length
        if len(description) < 10:
            flash('Please provide a detailed description (at least 10 characters).', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 4. Validation: Location length
        if len(location) < 3 or len(location) > 100:
            flash('Location must be between 3 and 100 characters long.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 5. Validation: Category existence
        try:
            category_id = int(category_id_str)
            category = db.session.get(Category, category_id)
            if not category:
                flash('Please select a valid category from the list.', 'danger')
                return render_template('user/submit.html', categories=categories, form_data=request.form)
        except (ValueError, TypeError):
            flash('Invalid category selected.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 6. Validation: Severity rating (1 to 5)
        try:
            severity = int(severity_str)
            if severity < 1 or severity > 5:
                flash('Severity must be a rating between 1 (Low) and 5 (Critical).', 'danger')
                return render_template('user/submit.html', categories=categories, form_data=request.form)
        except (ValueError, TypeError):
            flash('Severity must be an integer value between 1 and 5.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 7. Validation: Affected users count (>= 1)
        try:
            affected_users = int(affected_users_str)
            if affected_users < 1:
                flash('Affected users count must be at least 1.', 'danger')
                return render_template('user/submit.html', categories=categories, form_data=request.form)
        except (ValueError, TypeError):
            flash('Affected users count must be a positive integer.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 8. Save complaint to database
        try:
            new_complaint = Complaint(
                user_id=current_user.user_id,
                category_id=category_id,
                title=title,
                description=description,
                location=location,
                severity=severity,
                affected_users=affected_users,
                queue_status='Queued',
                resolution_status='Open'
            )
            db.session.add(new_complaint)
            db.session.commit()
        except Exception as db_err:
            db.session.rollback()
            flash('A database error occurred while saving your complaint. Please try again.', 'danger')
            return render_template('user/submit.html', categories=categories, form_data=request.form)

        # 9. Trigger automated processing pipeline
        try:
            process_complaint_pipeline(new_complaint.complaint_id)
            flash(
                f'Complaint #{new_complaint.complaint_id} ("{new_complaint.title}") submitted successfully and processed by the priority engine.',
                'success'
            )
        except Exception as pipe_err:
            flash(
                f'Complaint #{new_complaint.complaint_id} was submitted successfully, but automated processing encountered an error. It will be reviewed manually.',
                'warning'
            )

        return redirect(url_for('user.complaint_detail', complaint_id=new_complaint.complaint_id))

    return render_template('user/submit.html', categories=categories, form_data=None)


@user_bp.route('/complaint/<int:complaint_id>')
@login_required
def complaint_detail(complaint_id):
    """
    Displays full details of a specific complaint.
    Strictly verifies ownership to prevent unauthorized access.
    """
    complaint = db.session.get(Complaint, complaint_id)
    if not complaint:
        abort(404)

    # Ownership check: Normal users can only inspect their own complaints
    if current_user.role == 'user' and complaint.user_id != current_user.user_id:
        abort(403)

    return render_template('user/complaint_detail.html', complaint=complaint)


@user_bp.route('/track/<int:complaint_id>')
@login_required
def track_complaint(complaint_id):
    """
    Detailed tracking view of a specific complaint showing its complete
    lifecycle history timeline from complaint_history records.
    Strictly verifies ownership to prevent unauthorized access.
    """
    complaint = db.session.get(Complaint, complaint_id)
    if not complaint:
        abort(404)

    # Ownership check: Normal users can only track their own complaints
    if current_user.role == 'user' and complaint.user_id != current_user.user_id:
        abort(403)

    # Retrieve chronological history records
    history = ComplaintHistory.query.filter_by(
        complaint_id=complaint_id
    ).order_by(ComplaintHistory.changed_at.asc()).all()

    return render_template('user/track.html', complaint=complaint, history=history)
