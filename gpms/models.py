from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import os

db = SQLAlchemy()

class Department(db.Model):
    """Department Model"""
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    users = db.relationship('User', backref='department', lazy=True)
    
    def __repr__(self):
        return f'<Department {self.name}>'


class User(UserMixin, db.Model):
    """User Model - Supports Admin, Security, Employee, Visitor, Student"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='employee', nullable=False)  # admin, security, employee, visitor, student
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    gate_passes = db.relationship('GatePass', backref='user', lazy=True, foreign_keys='GatePass.user_id')
    approved_passes = db.relationship('GatePass', backref='approver', lazy=True, foreign_keys='GatePass.approved_by')
    logs = db.relationship('Log', backref='user_logs', lazy=True, foreign_keys='Log.user_id')
    security_logs = db.relationship('Log', backref='security_officer', lazy=True, foreign_keys='Log.security_officer_id')
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_security(self):
        return self.role == 'security'
    
    def is_user(self):
        return self.role in ['employee', 'visitor', 'student']


class GatePass(db.Model):
    """Gate Pass Model"""
    __tablename__ = 'gate_passes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Pass Details
    pass_type = db.Column(db.String(50), nullable=False)  # visitor, employee, student, contractor
    purpose = db.Column(db.String(500), nullable=False)
    
    # Dates and Times
    visit_date = db.Column(db.Date, nullable=False)
    expected_in = db.Column(db.Time, nullable=True)  # Expected check-in time (from request)
    expected_out = db.Column(db.Time, nullable=True)  # Expected check-out time (from request)
    check_in_time = db.Column(db.DateTime, nullable=True)  # Actual check-in time
    check_out_time = db.Column(db.DateTime, nullable=True)  # Actual check-out time
    
    # Status: pending, approved, rejected, checked_in, checked_out
    status = db.Column(db.String(50), default='pending', nullable=False)
    
    # Approval details
    approval_remarks = db.Column(db.Text, nullable=True)
    rejection_reason = db.Column(db.Text, nullable=True)
    approval_date = db.Column(db.DateTime, nullable=True)  # Date when pass was approved
    
    # QR Code reference
    qr_code_path = db.Column(db.String(500), nullable=True)
    # Numeric pass code that can be used by security to check-in/out
    pass_code = db.Column(db.String(20), unique=True, nullable=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    logs = db.relationship('Log', backref='gate_pass', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<GatePass {self.id} - {self.status}>'
    
    def get_qr_code_filename(self):
        """Generate QR code filename"""
        return f'pass_{self.id}_qr.png'
    
    def is_expired(self):
        """Check if pass validity has expired"""
        from datetime import date
        return self.visit_date < date.today()


class Log(db.Model):
    """Log Model for tracking activity and audit trail"""
    __tablename__ = 'logs'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Related entities
    pass_id = db.Column(db.Integer, db.ForeignKey('gate_passes.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    security_officer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Log Type: check_in, check_out, approval, rejection, cancellation
    log_type = db.Column(db.String(50), nullable=False)
    
    # Details
    description = db.Column(db.Text, nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Log {self.id} - {self.log_type}>'
