"""
Admin Routes - Module 2 (Member 1 - Ayeesha)
Responsibilities:
- Admin & staff dashboard with KPI statistics & Chart.js data
- View all complaints with multi-attribute search, filter, and sort
- Complaint details inspection with impact & algorithmic intelligence metrics
- Secure complaint resolution status updates with audit trail logging
- Strict staff department-level data isolation
"""
from flask import Blueprint, render_template, request, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from sqlalchemy import or_, func
from app.models import db, Complaint, Category, Department, User, IssueGroup, ComplaintHistory, SimilarityRecord

admin_bp = Blueprint('admin', __name__)


def admin_or_staff_required(f):
    """
    Decorator to restrict access strictly to admin or staff roles.
    Unauthenticated users are handled by @login_required (redirecting to login).
    Authenticated regular users ('user') receive HTTP 403 Forbidden.
    """
    from functools import wraps

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for('auth.login', next=request.path))
        if current_user.role not in ['admin', 'staff']:
            abort(403)
        return f(*args, **kwargs)

    return decorated_function


@admin_bp.route('/dashboard')
@login_required
@admin_or_staff_required
def dashboard():
    """
    Admin and Staff overview dashboard.
    - Admin users see system-wide statistics across all departments.
    - Staff users see statistics scoped strictly to their assigned department.
    - Staff accounts without an assigned department are denied access (HTTP 403).
    """
    if current_user.role == 'staff':
        if not current_user.department_id:
            abort(403)
        base_query = Complaint.query.join(Category).filter(
            Category.department_id == current_user.department_id
        )
        active_department = db.session.get(Department, current_user.department_id)
    else:
        base_query = Complaint.query
        active_department = None

    # Compute KPI statistics
    total_complaints = base_query.count()
    open_complaints = base_query.filter(Complaint.resolution_status == 'Open').count()
    assigned_complaints = base_query.filter(Complaint.resolution_status == 'Assigned').count()
    in_progress_complaints = base_query.filter(Complaint.resolution_status == 'In Progress').count()
    resolved_complaints = base_query.filter(Complaint.resolution_status == 'Resolved').count()
    closed_complaints = base_query.filter(Complaint.resolution_status == 'Closed').count()
    critical_complaints = base_query.filter(Complaint.priority_level == 'Critical').count()
    high_complaints = base_query.filter(Complaint.priority_level == 'High').count()
    medium_complaints = base_query.filter(Complaint.priority_level == 'Medium').count()
    low_complaints = base_query.filter(Complaint.priority_level == 'Low').count()

    stats = {
        'total': total_complaints,
        'open': open_complaints,
        'assigned': assigned_complaints,
        'in_progress': in_progress_complaints,
        'resolved': resolved_complaints,
        'closed': closed_complaints,
        'pending_total': open_complaints + assigned_complaints + in_progress_complaints,
        'resolved_total': resolved_complaints + closed_complaints,
        'critical': critical_complaints,
        'high': high_complaints,
        'medium': medium_complaints,
        'low': low_complaints,
    }

    # Chart.js data payloads
    priority_chart_data = {
        'labels': ['Critical', 'High', 'Medium', 'Low'],
        'counts': [critical_complaints, high_complaints, medium_complaints, low_complaints],
    }

    status_chart_data = {
        'labels': ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed'],
        'counts': [
            open_complaints,
            assigned_complaints,
            in_progress_complaints,
            resolved_complaints,
            closed_complaints,
        ],
    }

    # Department breakdown (for admin only)
    dept_stats = []
    if current_user.role == 'admin':
        dept_rows = (
            db.session.query(
                Department.department_name,
                func.count(Complaint.complaint_id).label('complaint_count'),
            )
            .join(Category, Category.department_id == Department.department_id)
            .outerjoin(Complaint, Complaint.category_id == Category.category_id)
            .group_by(Department.department_name)
            .order_by(func.count(Complaint.complaint_id).desc())
            .all()
        )
        dept_stats = [
            {'name': row.department_name, 'count': row.complaint_count}
            for row in dept_rows
        ]

    # Urgent complaints (unresolved, sorted by priority score descending)
    urgent_complaints = (
        base_query.filter(
            Complaint.resolution_status.in_(['Open', 'Assigned', 'In Progress'])
        )
        .order_by(
            Complaint.priority_score.desc(),
            Complaint.created_at.desc(),
        )
        .limit(5)
        .all()
    )

    return render_template(
        'admin/dashboard.html',
        stats=stats,
        priority_chart_data=priority_chart_data,
        status_chart_data=status_chart_data,
        dept_stats=dept_stats,
        urgent_complaints=urgent_complaints,
        active_department=active_department,
    )


@admin_bp.route('/complaints')
@login_required
@admin_or_staff_required
def complaint_list():
    """
    Search, filter, and sort complaint list.
    - Admin can view and filter across all categories and departments.
    - Staff is strictly scoped to their assigned department in backend SQL queries.
    - Staff accounts without an assigned department receive HTTP 403.
    """
    if current_user.role == 'staff':
        if not current_user.department_id:
            abort(403)
        query = Complaint.query.join(Category).join(Department).filter(
            Category.department_id == current_user.department_id
        )
        available_categories = Category.query.filter_by(
            department_id=current_user.department_id
        ).order_by(Category.category_name.asc()).all()
        available_departments = Department.query.filter_by(
            department_id=current_user.department_id
        ).all()
    else:
        query = Complaint.query.join(Category).join(Department)
        available_categories = Category.query.order_by(Category.category_name.asc()).all()
        available_departments = Department.query.order_by(Department.department_name.asc()).all()

    # Extract filter and search query parameters
    q = request.args.get('q', '').strip()
    category_id_arg = request.args.get('category_id', '').strip()
    department_id_arg = request.args.get('department_id', '').strip()
    status_arg = request.args.get('status', '').strip()
    priority_arg = request.args.get('priority', '').strip()
    sort_by = request.args.get('sort_by', 'priority_desc').strip()

    # 1. Keyword search (ID, Title, Description, Location)
    if q:
        if q.isdigit():
            query = query.filter(
                or_(
                    Complaint.complaint_id == int(q),
                    Complaint.title.ilike(f'%{q}%'),
                    Complaint.location.ilike(f'%{q}%'),
                )
            )
        else:
            query = query.filter(
                or_(
                    Complaint.title.ilike(f'%{q}%'),
                    Complaint.description.ilike(f'%{q}%'),
                    Complaint.location.ilike(f'%{q}%'),
                )
            )

    # 2. Category filter
    if category_id_arg and category_id_arg.isdigit():
        query = query.filter(Complaint.category_id == int(category_id_arg))

    # 3. Department filter (Admin only; staff is already locked)
    if current_user.role == 'admin' and department_id_arg and department_id_arg.isdigit():
        query = query.filter(Category.department_id == int(department_id_arg))

    # 4. Resolution status filter
    if status_arg in ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed']:
        query = query.filter(Complaint.resolution_status == status_arg)

    # 5. Priority level filter
    if priority_arg in ['Low', 'Medium', 'High', 'Critical']:
        query = query.filter(Complaint.priority_level == priority_arg)

    # 6. Sorting order
    if sort_by == 'priority_asc':
        query = query.order_by(
            Complaint.priority_score.asc(),
            Complaint.created_at.desc(),
        )
    elif sort_by == 'date_desc':
        query = query.order_by(Complaint.created_at.desc())
    elif sort_by == 'date_asc':
        query = query.order_by(Complaint.created_at.asc())
    elif sort_by == 'severity_desc':
        query = query.order_by(
            Complaint.severity.desc(),
            Complaint.priority_score.desc(),
        )
    else:  # default: priority_desc
        query = query.order_by(
            Complaint.priority_score.desc(),
            Complaint.created_at.desc(),
        )

    complaints = query.all()

    active_filters = {
        'q': q,
        'category_id': category_id_arg,
        'department_id': department_id_arg,
        'status': status_arg,
        'priority': priority_arg,
        'sort_by': sort_by,
    }

    return render_template(
        'admin/complaints.html',
        complaints=complaints,
        categories=available_categories,
        departments=available_departments,
        filters=active_filters,
    )


@admin_bp.route('/complaint/<int:complaint_id>')
@login_required
@admin_or_staff_required
def complaint_detail(complaint_id):
    """
    Detailed administrative inspection of a complaint.
    - Displays full content, impact, author info, intelligence factors, and status history.
    - Staff users are strictly forbidden (HTTP 403) from inspecting complaints
      outside their assigned department.
    """
    complaint = db.session.get(Complaint, complaint_id)
    if not complaint:
        abort(404)

    # Strict staff department boundary enforcement
    if current_user.role == 'staff':
        if not current_user.department_id or complaint.category.department_id != current_user.department_id:
            abort(403)

    # Chronological status history audit trail
    history = (
        ComplaintHistory.query.filter_by(complaint_id=complaint_id)
        .order_by(ComplaintHistory.changed_at.desc())
        .all()
    )

    # Similarity evaluations if available
    similarity_records = (
        SimilarityRecord.query.filter_by(complaint_id=complaint_id)
        .order_by(SimilarityRecord.evaluated_at.desc())
        .all()
    )

    allowed_statuses = ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed']

    return render_template(
        'admin/complaint_detail.html',
        complaint=complaint,
        history=history,
        similarity_records=similarity_records,
        allowed_statuses=allowed_statuses,
    )


@admin_bp.route('/complaint/<int:complaint_id>/status', methods=['POST'])
@login_required
@admin_or_staff_required
def update_status(complaint_id):
    """
    Handles resolution status updates with strict validation and audit logging.
    - Enforces department access control for staff accounts.
    - Does NOT create a duplicate history record if the status remains unchanged.
    - Atomically updates Complaint.resolution_status and records a new ComplaintHistory entry.
    """
    complaint = db.session.get(Complaint, complaint_id)
    if not complaint:
        abort(404)

    # Strict staff department boundary enforcement
    if current_user.role == 'staff':
        if not current_user.department_id or complaint.category.department_id != current_user.department_id:
            abort(403)

    new_status = request.form.get('resolution_status', '').strip()
    remarks = request.form.get('remarks', '').strip()

    # 1. Validation: Allowed resolution statuses
    allowed_statuses = ['Open', 'Assigned', 'In Progress', 'Resolved', 'Closed']
    if new_status not in allowed_statuses:
        flash('Invalid resolution status selected.', 'danger')
        return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

    # 2. Validation: Remarks length
    if len(remarks) < 5:
        flash('Please provide explanatory remarks (at least 5 characters) for the audit trail.', 'danger')
        return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

    # 3. Duplicate check: If status is already current, do not duplicate history
    if new_status == complaint.resolution_status:
        flash(
            f'Complaint #{complaint_id} resolution status is already "{new_status}". No new history record was added.',
            'info',
        )
        return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))

    # 4. Atomic transaction update
    try:
        old_status = complaint.resolution_status
        complaint.resolution_status = new_status

        history_entry = ComplaintHistory(
            complaint_id=complaint.complaint_id,
            actor_id=current_user.user_id,
            status_type='resolution_status',
            old_value=old_status,
            new_value=new_status,
            remarks=remarks,
        )
        db.session.add(history_entry)
        db.session.commit()
        flash(
            f'Complaint #{complaint_id} resolution status updated to "{new_status}" successfully.',
            'success',
        )
    except Exception as err:
        db.session.rollback()
        flash('A database error occurred while updating the complaint status. Please try again.', 'danger')

    return redirect(url_for('admin.complaint_detail', complaint_id=complaint_id))
