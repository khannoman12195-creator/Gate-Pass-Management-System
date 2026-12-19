from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, send_file
from flask_login import login_required, current_user
from ..models import db, User, GatePass, Log, Department
from ..forms import ApprovePassForm, AddSecurityForm, DepartmentForm
from datetime import datetime, date, timedelta
import calendar
from sqlalchemy import func, and_
from functools import wraps
import io
import csv
import os
from flask import current_app
import random

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/qr/<int:pass_id>')
@admin_required
def get_qr_code(pass_id):
    """Serve QR code image for a pass"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if not gate_pass.qr_code_path:
        flash('QR code not available for this pass.', 'danger')
        return redirect(url_for('admin.manage_passes'))
    
    try:
        # Construct absolute path to QR code file
        app_root = current_app.root_path
        project_root = os.path.dirname(app_root)
        file_path = os.path.join(project_root, "static", gate_pass.qr_code_path)
        
        if not os.path.exists(file_path):
            print(f"✗ QR code file not found: {file_path}")
            flash('QR code file not found.', 'danger')
            return redirect(url_for('admin.pass_details', pass_id=pass_id))
        
        print(f"✓ Serving QR code from: {file_path}")
        return send_file(file_path, mimetype='image/png')
    
    except Exception as e:
        print(f"✗ Error serving QR code: {str(e)}")
        flash(f'Error loading QR code: {str(e)}', 'danger')
        return redirect(url_for('admin.pass_details', pass_id=pass_id))


@admin_bp.route('/dashboard')
@admin_required
def admin_dashboard():
    """Admin Dashboard with analytics"""
    today = date.today()
    
    # Statistics
    total_passes_today = GatePass.query.filter(
        func.date(GatePass.created_at) == today
    ).count()
    
    pending_passes = GatePass.query.filter_by(status='pending').count()
    
    checked_in_today = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'checked_in'
    ).count()
    
    rejected_passes = GatePass.query.filter_by(status='rejected').count()
    
    total_users = User.query.filter_by(role='employee').count()
    visitors = User.query.filter_by(role='visitor').count()
    students = User.query.filter_by(role='student').count()
    
    # Recently approved passes
    recent_passes = GatePass.query.filter_by(status='approved').order_by(
        GatePass.approval_date.desc()
    ).limit(5).all()
    
    # Currently inside
    currently_inside = GatePass.query.filter(
        GatePass.status == 'checked_in',
        func.date(GatePass.created_at) == today
    ).all()
    
    # Daily stats for last 7 days
    daily_stats = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = GatePass.query.filter(
            func.date(GatePass.created_at) == day
        ).count()
        daily_stats.append({
            'date': day.strftime('%a'),
            'count': count
        })
    
    # Stats by pass type
    pass_type_stats = db.session.query(
        GatePass.pass_type,
        func.count(GatePass.id)
    ).group_by(GatePass.pass_type).all()
    
    return render_template('admin/dashboard.html',
                         total_passes_today=total_passes_today,
                         pending_passes=pending_passes,
                         checked_in_today=checked_in_today,
                         rejected_passes=rejected_passes,
                         total_users=total_users,
                         visitors=visitors,
                         students=students,
                         recent_passes=recent_passes,
                         currently_inside=currently_inside,
                         daily_stats=daily_stats,
                         pass_type_stats=pass_type_stats)


@admin_bp.route('/manage-passes')
@admin_required
def manage_passes():
    """View all gate passes"""
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', 'all')
    pass_type = request.args.get('type', 'all')
    
    query = GatePass.query
    
    if status != 'all':
        query = query.filter_by(status=status)
    
    if pass_type != 'all':
        query = query.filter_by(pass_type=pass_type)
    
    passes = query.order_by(GatePass.created_at.desc()).paginate(page=page, per_page=10)
    
    return render_template('admin/manage_passes.html', passes=passes)


@admin_bp.route('/pass/<int:pass_id>/approve', methods=['GET', 'POST'])
@admin_required
def approve_pass(pass_id):
    """Approve/Reject gate pass"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if gate_pass.status != 'pending':
        flash('This pass has already been processed.', 'warning')
        return redirect(url_for('admin.manage_passes'))
    
    form = ApprovePassForm()
    
    if form.validate_on_submit():
        try:
            gate_pass.status = form.status.data
            gate_pass.approved_by = current_user.id
            gate_pass.approval_date = datetime.utcnow()
            
            if form.status.data == 'rejected':
                gate_pass.rejection_reason = form.rejection_reason.data
                print(f"✓ Pass {pass_id} marked as REJECTED")
            else:
                # Generate QR code for approved pass
                print(f"→ Generating QR code for pass {pass_id}...")
                # Ensure a numeric pass code exists for manual entry by security
                if not gate_pass.pass_code:
                    gate_pass.pass_code = generate_unique_pass_code()

                generate_qr_code(gate_pass)
                print(f"✓ Pass {pass_id} marked as APPROVED with QR code: {gate_pass.qr_code_path}")
            
            db.session.commit()
            print(f"✓ Pass {pass_id} committed to database")
            
            status_text = 'approved' if form.status.data == 'approved' else 'rejected'
            flash(f'Pass has been {status_text}.', 'success')
            return redirect(url_for('admin.manage_passes'))
        
        except Exception as e:
            db.session.rollback()
            print(f"✗ Error in approve_pass: {str(e)}")
            import traceback
            traceback.print_exc()
            flash(f'Error processing pass: {str(e)}', 'danger')
            return render_template('admin/approve_pass.html', form=form, gate_pass=gate_pass)
    
    return render_template('admin/approve_pass.html', form=form, gate_pass=gate_pass)


@admin_bp.route('/pass/<int:pass_id>/details')
@admin_required
def pass_details(pass_id):
    """View pass details"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    logs = Log.query.filter_by(pass_id=pass_id).all()
    
    return render_template('admin/pass_details.html', gate_pass=gate_pass, logs=logs)


@admin_bp.route('/security-staff')
@admin_required
def manage_security():
    """Manage security staff"""
    page = request.args.get('page', 1, type=int)
    security_staff = User.query.filter_by(role='security').paginate(page=page, per_page=10)
    
    return render_template('admin/manage_security.html', security_staff=security_staff)


@admin_bp.route('/security-staff/add', methods=['GET', 'POST'])
@admin_required
def add_security():
    """Add new security staff"""
    form = AddSecurityForm()
    
    if form.validate_on_submit():
        # Generate username from email
        username = form.email.data.split('@')[0]
        
        security_user = User(
            username=username,
            full_name=form.name.data,
            email=form.email.data,
            phone=form.phone.data,
            password=form.password.data,
            role='security'
        )
        
        db.session.add(security_user)
        db.session.commit()
        
        flash('Security staff added successfully!', 'success')
        return redirect(url_for('admin.manage_security'))
    
    return render_template('admin/add_security.html', form=form)


@admin_bp.route('/security-staff/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_security(user_id):
    """Delete security staff"""
    if user_id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('admin.manage_security'))
    
    user = User.query.get_or_404(user_id)
    
    if user.role != 'security':
        flash('Can only delete security staff.', 'danger')
        return redirect(url_for('admin.manage_security'))
    
    db.session.delete(user)
    db.session.commit()
    
    flash('Security staff deleted successfully.', 'success')
    return redirect(url_for('admin.manage_security'))


@admin_bp.route('/departments')
@admin_required
def manage_departments():
    """Manage departments"""
    page = request.args.get('page', 1, type=int)
    departments = Department.query.paginate(page=page, per_page=10)
    
    return render_template('admin/manage_departments.html', departments=departments)


@admin_bp.route('/departments/add', methods=['GET', 'POST'])
@admin_required
def add_department():
    """Add new department"""
    form = DepartmentForm()
    
    if form.validate_on_submit():
        department = Department(name=form.name.data)
        db.session.add(department)
        db.session.commit()
        
        flash('Department added successfully!', 'success')
        return redirect(url_for('admin.manage_departments'))
    
    return render_template('admin/add_department.html', form=form)


@admin_bp.route('/departments/<int:dept_id>/delete', methods=['POST'])
@admin_required
def delete_department(dept_id):
    """Delete department"""
    department = Department.query.get_or_404(dept_id)
    
    # Check if department has users
    if department.users:
        flash('Cannot delete department with active users.', 'danger')
        return redirect(url_for('admin.manage_departments'))
    
    db.session.delete(department)
    db.session.commit()
    
    flash('Department deleted successfully.', 'success')
    return redirect(url_for('admin.manage_departments'))


@admin_bp.route('/users')
@admin_required
def manage_users():
    """Manage users"""
    page = request.args.get('page', 1, type=int)
    role = request.args.get('role', 'all')
    
    query = User.query.filter(User.role != 'admin')
    
    if role != 'all':
        query = query.filter_by(role=role)
    
    users = query.order_by(User.created_at.desc()).paginate(page=page, per_page=10)
    
    return render_template('admin/manage_users.html', users=users)


@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    """Activate/Deactivate user"""
    user = User.query.get_or_404(user_id)
    
    if user.id == current_user.id:
        flash('You cannot deactivate your own account.', 'danger')
        return redirect(url_for('admin.manage_users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'User {status} successfully.', 'success')
    return redirect(url_for('admin.manage_users'))


@admin_bp.route('/reports/daily')
@admin_required
def daily_report():
    """Daily report"""
    report_date = request.args.get('date', date.today().strftime('%Y-%m-%d'))
    
    try:
        report_date = datetime.strptime(report_date, '%Y-%m-%d').date()
    except:
        report_date = date.today()
    
    passes = GatePass.query.filter(
        func.date(GatePass.created_at) == report_date
    ).all()
    
    checked_in = sum(1 for p in passes if p.status == 'checked_in')
    checked_out = sum(1 for p in passes if p.status == 'checked_out')
    pending = sum(1 for p in passes if p.status == 'pending')
    approved = sum(1 for p in passes if p.status == 'approved')
    rejected = sum(1 for p in passes if p.status == 'rejected')
    
    return render_template('admin/daily_report.html',
                         report_date=report_date,
                         passes=passes,
                         checked_in=checked_in,
                         checked_out=checked_out,
                         pending=pending,
                         approved=approved,
                         rejected=rejected)


@admin_bp.route('/reports/monthly')
@admin_required
def monthly_report():
    """Monthly report"""
    year = request.args.get('year', date.today().year, type=int)
    month = request.args.get('month', date.today().month, type=int)
    
    passes = GatePass.query.filter(
        func.extract('year', GatePass.created_at) == year,
        func.extract('month', GatePass.created_at) == month
    ).all()
    
    # Build daily totals for 'total' from passes and 'checked_in'/'checked_out' from logs
    daily_data = {}
    for pass_obj in passes:
        day = pass_obj.created_at.date()
        if day not in daily_data:
            daily_data[day] = {'total': 0, 'checked_in': 0, 'checked_out': 0}

        daily_data[day]['total'] += 1

    # Gather logs for the month to count check-ins and check-outs per day
    logs = Log.query.filter(
        func.extract('year', Log.created_at) == year,
        func.extract('month', Log.created_at) == month,
        Log.log_type.in_(['check_in', 'check_out'])
    ).all()

    for log in logs:
        day = log.created_at.date()
        if day not in daily_data:
            daily_data[day] = {'total': 0, 'checked_in': 0, 'checked_out': 0}

        if log.log_type == 'check_in':
            daily_data[day]['checked_in'] += 1
        elif log.log_type == 'check_out':
            daily_data[day]['checked_out'] += 1

    # Sort daily items for template
    daily_items = sorted(daily_data.items())

    # Counts for header summary
    total_passes = len(passes)
    approved_count = GatePass.query.filter(
        func.extract('year', GatePass.created_at) == year,
        func.extract('month', GatePass.created_at) == month,
        GatePass.status == 'approved'
    ).count()

    checked_in_count = Log.query.filter(
        func.extract('year', Log.created_at) == year,
        func.extract('month', Log.created_at) == month,
        Log.log_type == 'check_in'
    ).count()

    checked_out_count = Log.query.filter(
        func.extract('year', Log.created_at) == year,
        func.extract('month', Log.created_at) == month,
        Log.log_type == 'check_out'
    ).count()

    # Provide a date object for the month and start/end strings for export
    try:
        report_month = date(year, month, 1)
    except Exception:
        report_month = date.today().replace(day=1)

    last_day = calendar.monthrange(report_month.year, report_month.month)[1]
    start_date = date(report_month.year, report_month.month, 1).strftime('%Y-%m-%d')
    end_date = date(report_month.year, report_month.month, last_day).strftime('%Y-%m-%d')

    return render_template('admin/monthly_report.html',
                         year=year,
                         month=month,
                         passes=passes,
                         daily_items=daily_items,
                         report_month=report_month,
                         start_date=start_date,
                         end_date=end_date,
                         total_passes=total_passes,
                         approved_count=approved_count,
                         checked_in_count=checked_in_count,
                         checked_out_count=checked_out_count)


@admin_bp.route('/reports/export-csv')
@admin_required
def export_csv():
    """Export passes to CSV"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = GatePass.query
    
    if start_date:
        query = query.filter(GatePass.created_at >= start_date)
    
    if end_date:
        query = query.filter(GatePass.created_at <= end_date)
    
    passes = query.all()
    
    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow(['Pass ID', 'User Name', 'Email', 'Pass Type', 'Purpose', 'Visit Date', 'Status', 'Created Date'])
    
    for p in passes:
        writer.writerow([
            p.id,
            p.user.full_name,
            p.user.email,
            p.pass_type,
            p.purpose,
            p.visit_date,
            p.status,
            p.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'gate_pass_report_{date.today()}.csv'
    )


@admin_bp.route('/api/pass-stats')
@admin_required
def api_pass_stats():
    """API endpoint for pass statistics"""
    today = date.today()
    
    # Last 7 days data
    daily_data = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = GatePass.query.filter(
            func.date(GatePass.created_at) == day
        ).count()
        daily_data.append({
            'date': day.strftime('%m-%d'),
            'count': count
        })
    
    return jsonify(daily_data)


def generate_qr_code(gate_pass):
    """Generate QR code for gate pass"""
    import qrcode
    import os
    from flask import current_app
    
    try:
        # Get the absolute path to the project root
        app_root = current_app.root_path
        project_root = os.path.dirname(app_root)  # Go up from gpms/ to project root
        
        # Ensure QR code directory exists
        qr_dir = os.path.join(project_root, "static", "qr_codes")
        if not os.path.exists(qr_dir):
            os.makedirs(qr_dir, exist_ok=True)
            print(f"✓ Created QR directory: {qr_dir}")
        
        print(f"→ QR directory: {qr_dir}")
        print(f"→ Project root: {project_root}")
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        
        # QR code data
        # Include numeric pass_code in QR to support manual entry
        qr_data = f"PASS_ID:{gate_pass.id}|PASS_CODE:{gate_pass.pass_code or ''}|USER:{gate_pass.user.full_name}|TYPE:{gate_pass.pass_type}|DATE:{gate_pass.visit_date}"
        
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save QR code with absolute path
        filename = gate_pass.get_qr_code_filename()
        abs_filepath = os.path.join(qr_dir, filename)
        
        img.save(abs_filepath)
        print(f"✓ File saved to: {abs_filepath}")
        
        # Verify file exists
        if os.path.exists(abs_filepath):
            print(f"✓ File verified to exist: {os.path.getsize(abs_filepath)} bytes")
        else:
            print(f"✗ File does not exist after save: {abs_filepath}")
        
        # Store only the relative path without 'static/' prefix for use with url_for()
        gate_pass.qr_code_path = f"qr_codes/{filename}"
        
        print(f"✓ QR Code generated successfully: {abs_filepath}")
        print(f"✓ QR Code path stored in DB: {gate_pass.qr_code_path}")
        
    except Exception as e:
        print(f"✗ Error generating QR code: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


def generate_unique_pass_code(length: int = 6) -> str:
    """Generate a unique numeric pass code of given length."""
    from ..models import GatePass

    attempts = 0
    while attempts < 50:
        code = ''.join(str(random.randint(0, 9)) for _ in range(length))
        existing = GatePass.query.filter_by(pass_code=code).first()
        if not existing:
            return code
        attempts += 1

    # Fallback: use timestamp-based code
    import time
    return str(int(time.time()))[-length:]
