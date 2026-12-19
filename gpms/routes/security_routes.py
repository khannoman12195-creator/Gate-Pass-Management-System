from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from ..models import db, User, GatePass, Log
from ..forms import CheckInForm, CheckOutForm
from datetime import datetime, date
from sqlalchemy import func, or_
from functools import wraps
import re

security_bp = Blueprint('security', __name__, url_prefix='/security')

def security_required(f):
    """Decorator to require security role"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.role != 'security':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


@security_bp.route('/dashboard')
@security_required
def security_dashboard():
    """Security Dashboard"""
    today = date.today()
    
    # Today's statistics
    total_passes_today = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'approved'
    ).count()
    
    checked_in_today = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'checked_in'
    ).count()
    
    checked_out_today = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'checked_out'
    ).count()
    
    pending_checkout = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'checked_in'
    ).count()
    
    # Currently inside
    currently_inside = GatePass.query.filter(
        GatePass.status == 'checked_in',
        func.date(GatePass.created_at) == today
    ).all()
    
    # Recent activity
    recent_logs = Log.query.filter(
        func.date(Log.created_at) == today
    ).order_by(Log.created_at.desc()).limit(10).all()
    
    return render_template('security/dashboard.html',
                         total_passes_today=total_passes_today,
                         checked_in_today=checked_in_today,
                         checked_out_today=checked_out_today,
                         pending_checkout=pending_checkout,
                         currently_inside=currently_inside,
                         recent_logs=recent_logs)


@security_bp.route('/check-in', methods=['GET', 'POST'])
@security_required
def check_in():
    """Check-in pass holder"""
    form = CheckInForm()
    
    if form.validate_on_submit():
        qr_code = form.qr_code.data.strip()
        
        # Extract Pass ID from QR code
        # QR format: PASS_ID:123|USER:Name|TYPE:employee|DATE:2024-01-15
        try:
            pass_id_match = re.search(r'PASS_ID:(\d+)', qr_code)
            if pass_id_match:
                pass_id = int(pass_id_match.group(1))
                gate_pass = GatePass.query.get(pass_id)
            else:
                gate_pass = None
                # Allow plain numeric pass ID or numeric pass_code to be pasted (e.g., "123")
                if qr_code.isdigit():
                    # Try by primary key first
                    numeric_id = int(qr_code)
                    gate_pass = GatePass.query.get(numeric_id)
                    # If not found, try pass_code lookup
                    if not gate_pass:
                        gate_pass = GatePass.query.filter_by(pass_code=qr_code).first()
                else:
                    # Try extracting PASS_CODE: if someone pasted full payload
                    pass_code_match = re.search(r'PASS_CODE:(\d+)', qr_code)
                    if pass_code_match:
                        pc = pass_code_match.group(1)
                        gate_pass = GatePass.query.filter_by(pass_code=pc).first()

                if not gate_pass:
                    flash('Invalid QR code or pass code. Paste PASS_ID:123, PASS_CODE:123456 or the numeric code.', 'danger')
                    return render_template('security/check_in.html', form=form)

            # Ensure pass_id is set from the resolved gate_pass
            pass_id = gate_pass.id

            if not gate_pass:
                flash('Pass not found.', 'danger')
                return render_template('security/check_in.html', form=form)
            
            if gate_pass.status != 'approved':
                flash(f'Pass status is {gate_pass.status}. Cannot check-in.', 'danger')
                return render_template('security/check_in.html', form=form)
            
            # Check if already checked in today (by log_type)
            existing_checkin = Log.query.filter_by(pass_id=pass_id, log_type='check_in').filter(
                func.date(Log.created_at) == date.today()
            ).first()

            if existing_checkin:
                flash('Pass already checked-in today.', 'warning')
                return render_template('security/check_in.html', form=form)

            # Create check-in log and update gate pass timestamps/status
            log = Log(
                pass_id=pass_id,
                user_id=gate_pass.user_id,
                security_officer_id=current_user.id,
                log_type='check_in',
                remarks=form.remarks.data
            )
            db.session.add(log)

            # Update pass timestamps and status
            gate_pass.check_in_time = datetime.utcnow()
            gate_pass.status = 'checked_in'
            
            db.session.commit()
            
            flash(f'Checked-in: {gate_pass.user.full_name}. Welcome!', 'success')
            return redirect(url_for('security.check_in'))
        
        except Exception as e:
            flash(f'Error processing QR code: {str(e)}', 'danger')
            return render_template('security/check_in.html', form=form)
    
    return render_template('security/check_in.html', form=form)


@security_bp.route('/check-out', methods=['GET', 'POST'])
@security_required
def check_out():
    """Check-out pass holder"""
    form = CheckOutForm()
    # Find checked-in passes for today using the actual check_in_time
    today = date.today()
    checked_in_passes = GatePass.query.filter(
        GatePass.status == 'checked_in',
        func.date(GatePass.check_in_time) == today
    ).all()

    if form.validate_on_submit():
        if not checked_in_passes:
            flash('No checked-in passes found for today.', 'info')
            return render_template('security/check_out.html', form=form, passes=None)

        return render_template('security/check_out.html', form=form, passes=checked_in_passes)

    # On GET show the list as well (if any)
    return render_template('security/check_out.html', form=form, passes=checked_in_passes if checked_in_passes else None)


@security_bp.route('/check-out/<int:pass_id>', methods=['POST'])
@security_required
def confirm_check_out(pass_id):
    """Confirm check-out"""
    gate_pass = GatePass.query.get_or_404(pass_id)
    
    if gate_pass.status != 'checked_in':
        flash('Pass is not checked-in.', 'danger')
        return redirect(url_for('security.check_out'))
    
    # Verify there was a check-in log for today
    checkin_log = Log.query.filter_by(pass_id=pass_id, log_type='check_in').filter(
        func.date(Log.created_at) == date.today()
    ).first()

    if not checkin_log:
        flash('No check-in record found.', 'danger')
        return redirect(url_for('security.check_out'))

    # Record check-out timestamp on pass and create a check-out log
    gate_pass.check_out_time = datetime.utcnow()
    gate_pass.status = 'checked_out'

    checkout_log = Log(
        pass_id=pass_id,
        user_id=gate_pass.user_id,
        security_officer_id=current_user.id,
        log_type='check_out',
        remarks=None
    )
    db.session.add(checkout_log)

    db.session.commit()

    flash(f'Checked-out: {gate_pass.user.full_name}. Thank you!', 'success')
    return redirect(url_for('security.check_out'))


@security_bp.route('/today-logs')
@security_required
def today_logs():
    """View today's logs"""
    today = date.today()
    # Show one row per GatePass for today's passes
    # Only include passes that were actually checked in/out today (avoid listing unused passes)
    passes = GatePass.query.filter(
        or_(
            # checked in today
            func.date(GatePass.check_in_time) == today,
            # or checked out today
            func.date(GatePass.check_out_time) == today
        )
    ).order_by(GatePass.check_in_time.desc()).all()

    return render_template('security/today_logs.html', passes=passes)


@security_bp.route('/currently-inside')
@security_required
def currently_inside():
    """View who is currently inside"""
    today = date.today()
    
    currently_inside_passes = GatePass.query.filter(
        GatePass.status == 'checked_in',
        func.date(GatePass.created_at) == today
    ).order_by(GatePass.created_at.asc()).all()
    
    return render_template('security/currently_inside.html', 
                         passes=currently_inside_passes)


@security_bp.route('/api/qr-info/<int:pass_id>')
@security_required
def api_qr_info(pass_id):
    """API endpoint to get pass info"""
    gate_pass = GatePass.query.get(pass_id)
    
    if not gate_pass:
        return jsonify({'error': 'Pass not found'}), 404
    
    if gate_pass.status != 'approved':
        return jsonify({'error': f'Pass status is {gate_pass.status}'}), 400
    
    return jsonify({
        'id': gate_pass.id,
        'user_name': gate_pass.user.name,
        'pass_type': gate_pass.pass_type,
        'purpose': gate_pass.purpose,
        'visit_date': gate_pass.visit_date.strftime('%Y-%m-%d'),
        'expected_in': gate_pass.expected_in.strftime('%H:%M'),
        'expected_out': gate_pass.expected_out.strftime('%H:%M'),
        'status': gate_pass.status
    })


@security_bp.route('/api/today-stats')
@security_required
def api_today_stats():
    """API endpoint for today's statistics"""
    today = date.today()
    
    total_checked_in = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status.in_(['checked_in', 'checked_out'])
    ).count()
    
    currently_inside_count = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'checked_in'
    ).count()
    
    checked_out_count = GatePass.query.filter(
        func.date(GatePass.created_at) == today,
        GatePass.status == 'checked_out'
    ).count()
    
    return jsonify({
        'total_checked_in': total_checked_in,
        'currently_inside': currently_inside_count,
        'checked_out': checked_out_count
    })
