from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file
from flask_login import login_required, current_user
from ..models import db, User, GatePass, Log
from ..forms import GatePassForm, EditProfileForm
from datetime import datetime, date
from sqlalchemy import func
import io
import os
from flask import current_app

user_bp = Blueprint('user', __name__, url_prefix='/user')


@user_bp.route('/qr/<int:pass_id>')
@login_required
def get_qr_code(pass_id):
    """Serve QR code image for a pass"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    # Only allow user to view their own QR code
    if gate_pass.user_id != current_user.id:
        flash('You do not have permission to view this QR code.', 'danger')
        return redirect(url_for('user.my_passes'))
    
    if not gate_pass.qr_code_path:
        flash('QR code not available for this pass.', 'danger')
        return redirect(url_for('user.view_pass', pass_id=pass_id))
    
    try:
        # Construct absolute path to QR code file
        app_root = current_app.root_path
        project_root = os.path.dirname(app_root)
        file_path = os.path.join(project_root, "static", gate_pass.qr_code_path)
        
        if not os.path.exists(file_path):
            print(f"✗ QR code file not found: {file_path}")
            flash('QR code file not found.', 'danger')
            return redirect(url_for('user.view_pass', pass_id=pass_id))
        
        print(f"✓ Serving QR code from: {file_path}")
        return send_file(file_path, mimetype='image/png')
    
    except Exception as e:
        print(f"✗ Error serving QR code: {str(e)}")
        flash(f'Error loading QR code: {str(e)}', 'danger')
        return redirect(url_for('user.view_pass', pass_id=pass_id))


@user_bp.route('/dashboard')
@login_required
def user_dashboard():
    """User Dashboard"""
    # Check if user is actually a regular user (not admin or security)
    if current_user.role not in ['employee', 'visitor', 'student']:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    # User statistics
    total_passes = GatePass.query.filter_by(user_id=current_user.id).count()
    
    pending_passes = GatePass.query.filter_by(
        user_id=current_user.id,
        status='pending'
    ).count()
    
    approved_passes = GatePass.query.filter_by(
        user_id=current_user.id,
        status='approved'
    ).count()
    
    checked_in_today = GatePass.query.filter(
        GatePass.user_id == current_user.id,
        GatePass.status == 'checked_in',
        func.date(GatePass.created_at) == date.today()
    ).count()
    
    # Recent passes
    recent_passes = GatePass.query.filter_by(user_id=current_user.id).order_by(
        GatePass.created_at.desc()
    ).limit(5).all()
    
    return render_template('user/dashboard.html',
                         total_passes=total_passes,
                         pending_passes=pending_passes,
                         approved_passes=approved_passes,
                         checked_in_today=checked_in_today,
                         recent_passes=recent_passes)


@user_bp.route('/request-pass', methods=['GET', 'POST'])
@login_required
def request_pass():
    """Request a new gate pass"""
    if current_user.role not in ['employee', 'visitor', 'student']:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    form = GatePassForm()
    
    if form.validate_on_submit():
        # Validate times
        if form.expected_out.data <= form.expected_in.data:
            flash('Check-out time must be after check-in time.', 'danger')
            return render_template('user/request_pass.html', form=form)
        
        # Validate date is today or future
        if form.visit_date.data < date.today():
            flash('Visit date must be today or in the future.', 'danger')
            return render_template('user/request_pass.html', form=form)
        
        gate_pass = GatePass(
            user_id=current_user.id,
            pass_type=current_user.role,
            purpose=form.purpose.data,
            visit_date=form.visit_date.data,
            expected_in=form.expected_in.data,
            expected_out=form.expected_out.data,
            status='pending'
        )
        
        db.session.add(gate_pass)
        db.session.commit()
        
        flash('Pass request submitted successfully! Awaiting admin approval.', 'success')
        return redirect(url_for('user.my_passes'))
    
    return render_template('user/request_pass.html', form=form)


@user_bp.route('/my-passes')
@login_required
def my_passes():
    """View user's gate passes"""
    if current_user.role not in ['employee', 'visitor', 'student']:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = GatePass.query.filter_by(user_id=current_user.id)
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    passes = query.order_by(GatePass.created_at.desc()).paginate(page=page, per_page=10)
    
    return render_template('user/my_passes.html', passes=passes)


@user_bp.route('/pass/<int:pass_id>/view')
@login_required
def view_pass(pass_id):
    """View pass details"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if gate_pass.user_id != current_user.id:
        flash('You do not have permission to view this pass.', 'danger')
        return redirect(url_for('user.my_passes'))
    
    logs = Log.query.filter_by(pass_id=pass_id).all()
    
    return render_template('user/view_pass.html', gate_pass=gate_pass, logs=logs)


@user_bp.route('/pass/<int:pass_id>/download-qr')
@login_required
def download_qr(pass_id):
    """Download QR code for pass"""
    import os
    from flask import current_app
    
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if gate_pass.user_id != current_user.id:
        flash('You do not have permission to download this pass.', 'danger')
        return redirect(url_for('user.my_passes'))
    
    if not gate_pass.qr_code_path:
        flash('QR code not available for this pass.', 'danger')
        return redirect(url_for('user.view_pass', pass_id=pass_id))
    
    try:
        # Construct absolute path
        app_root = current_app.root_path
        project_root = os.path.dirname(app_root)
        file_path = os.path.join(project_root, "static", gate_pass.qr_code_path)
        
        if not os.path.exists(file_path):
            flash('QR code file not found.', 'danger')
            return redirect(url_for('user.view_pass', pass_id=pass_id))
        
        return send_file(file_path, as_attachment=True, download_name=f"pass_{pass_id}_qr.png")
    except Exception as e:
        flash(f'Could not download QR code: {str(e)}', 'danger')
        return redirect(url_for('user.view_pass', pass_id=pass_id))


@user_bp.route('/pass/<int:pass_id>/cancel', methods=['POST'])
@login_required
def cancel_pass(pass_id):
    """Cancel pass request"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if gate_pass.user_id != current_user.id:
        flash('You do not have permission to modify this pass.', 'danger')
        return redirect(url_for('user.my_passes'))
    
    if gate_pass.status not in ['pending', 'approved']:
        flash('Can only cancel pending or approved passes.', 'danger')
        return redirect(url_for('user.view_pass', pass_id=pass_id))
    
    gate_pass.status = 'cancelled'
    db.session.commit()
    
    flash('Pass cancelled successfully.', 'success')
    return redirect(url_for('user.my_passes'))


@user_bp.route('/profile')
@login_required
def profile():
    """View user profile"""
    return render_template('user/profile.html')


@user_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit user profile"""
    form = EditProfileForm()
    
    if form.validate_on_submit():
        current_user.full_name = form.name.data
        current_user.phone = form.phone.data
        
        if form.password.data:
            current_user.password = form.password.data
        
        db.session.commit()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('user.profile'))
    
    elif request.method == 'GET':
        form.name.data = current_user.full_name
        form.phone.data = current_user.phone
    
    return render_template('user/edit_profile.html', form=form)


@user_bp.route('/history')
@login_required
def history():
    """View pass history with logs"""
    page = request.args.get('page', 1, type=int)
    
    # Get user's passes with check-in/out logs
    user_passes = GatePass.query.filter_by(user_id=current_user.id).order_by(
        GatePass.created_at.desc()
    ).all()
    
    pass_history = []
    for pass_obj in user_passes:
        logs = Log.query.filter_by(pass_id=pass_obj.id).all()
        pass_history.append({
            'pass': pass_obj,
            'logs': logs
        })
    
    return render_template('user/history.html', pass_history=pass_history)


@user_bp.route('/statistics')
@login_required
def statistics():
    """View personal statistics"""
    total_passes = GatePass.query.filter_by(user_id=current_user.id).count()
    
    passes_by_status = db.session.query(
        GatePass.status,
        func.count(GatePass.id)
    ).filter_by(user_id=current_user.id).group_by(GatePass.status).all()
    
    total_visits = GatePass.query.filter(
        GatePass.user_id == current_user.id,
        GatePass.status.in_(['checked_in', 'checked_out'])
    ).count()
    
    return render_template('user/statistics.html',
                         total_passes=total_passes,
                         passes_by_status=passes_by_status,
                         total_visits=total_visits)
