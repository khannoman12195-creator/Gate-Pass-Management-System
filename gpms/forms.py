from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, DateField, TimeField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError
from .models import User, Department

class LoginForm(FlaskForm):
    """User Login Form"""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RegisterForm(FlaskForm):
    """User Registration Form"""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=3, max=120)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[Length(min=10, max=15)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    pass_type = SelectField('Registration Type', choices=[
        ('employee', 'Employee'),
        ('visitor', 'Visitor'),
        ('student', 'Student')
    ], validators=[DataRequired()])
    department_id = SelectField('Department', coerce=int)
    submit = SubmitField('Register')
    
    def __init__(self, *args, **kwargs):
        super(RegisterForm, self).__init__(*args, **kwargs)
        self.department_id.choices = [(d.id, d.name) for d in Department.query.all()]
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email.')


class GatePassForm(FlaskForm):
    """Gate Pass Request Form"""
    pass_type = SelectField('Pass Type', choices=[
        ('employee', 'Employee'),
        ('visitor', 'Visitor'),
        ('student', 'Student')
    ], validators=[DataRequired()])
    purpose = TextAreaField('Purpose of Visit', validators=[DataRequired(), Length(min=10, max=500)])
    visit_date = DateField('Visit Date', format='%Y-%m-%d', validators=[DataRequired()])
    expected_in = TimeField('Expected Check-In Time', format='%H:%M', validators=[DataRequired()])
    expected_out = TimeField('Expected Check-Out Time', format='%H:%M', validators=[DataRequired()])
    submit = SubmitField('Request Pass')


class ApprovePassForm(FlaskForm):
    """Admin Form to Approve/Reject Pass"""
    status = SelectField('Decision', choices=[
        ('approved', 'Approve'),
        ('rejected', 'Reject')
    ], validators=[DataRequired()])
    rejection_reason = TextAreaField('Rejection Reason (if applicable)', validators=[Length(max=500)])
    submit = SubmitField('Submit Decision')


class CheckInForm(FlaskForm):
    """Security Check-In Form"""
    qr_code = StringField('Scan QR Code', validators=[DataRequired()])
    remarks = TextAreaField('Remarks', validators=[Length(max=500)])
    submit = SubmitField('Check-In')


class CheckOutForm(FlaskForm):
    """Security Check-Out Form"""
    remarks = TextAreaField('Remarks', validators=[Length(max=500)])
    submit = SubmitField('Check-Out')


class AddSecurityForm(FlaskForm):
    """Admin Form to Add Security Staff"""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=3, max=120)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[Length(min=10, max=15)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Add Security Staff')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already exists.')


class EditProfileForm(FlaskForm):
    """User Profile Edit Form"""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=3, max=120)])
    phone = StringField('Phone Number', validators=[Length(min=10, max=15)])
    password = PasswordField('New Password (leave blank to keep current)', validators=[Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Update Profile')


class DepartmentForm(FlaskForm):
    """Department Management Form"""
    name = StringField('Department Name', validators=[DataRequired(), Length(min=3, max=120)])
    submit = SubmitField('Add Department')
    
    def validate_name(self, name):
        dept = Department.query.filter_by(name=name.data).first()
        if dept:
            raise ValidationError('Department already exists.')
