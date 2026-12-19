from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, current_user, login_user, logout_user
from .config import config
from .models import db, User, Department, GatePass, Log
from datetime import datetime, date
import os

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load config
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    
    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create QR code folder if doesn't exist
    qr_folder = app.config['QR_CODE_FOLDER']
    if not os.path.exists(qr_folder):
        os.makedirs(qr_folder, exist_ok=True)
    
    # Register blueprints
    from .routes.auth_routes import auth_bp
    from .routes.admin_routes import admin_bp
    from .routes.security_routes import security_bp
    from .routes.user_routes import user_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(security_bp)
    app.register_blueprint(user_bp)
    
    # Error handlers
    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('404.html'), 404
    
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('403.html'), 403
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('500.html'), 500
    
    # Home route
    @app.route('/')
    def index():
        if current_user.is_authenticated:
            if current_user.is_admin():
                return redirect(url_for('admin.admin_dashboard'))
            elif current_user.is_security():
                return redirect(url_for('security.security_dashboard'))
            else:
                return redirect(url_for('user.user_dashboard'))
        return render_template('index.html')
    
    # Context processors
    @app.context_processor
    def inject_now():
        return {'now': datetime.utcnow(), 'today': date.today()}

    # Jinja filters
    def _strftime(value, fmt='%Y-%m-%d'):
        try:
            return value.strftime(fmt) if value else ''
        except Exception:
            return ''

    app.jinja_env.filters['strftime'] = _strftime
    
    # Create database tables
    with app.app_context():
        db.create_all()
        
        # Create default admin if not exists
        admin = User.query.filter_by(email='admin@gpms.com').first()
        if not admin:
            admin = User(
                username='admin',
                full_name='System Administrator',
                email='admin@gpms.com',
                phone='0000000000',
                password='admin123',
                role='admin',
                is_active=True
            )
            db.session.add(admin)
            
            # Create default departments
            departments = [
                Department(name='IT Department'),
                Department(name='HR Department'),
                Department(name='Finance Department'),
                Department(name='Operations'),
                Department(name='Administration')
            ]
            
            for dept in departments:
                db.session.add(dept)
            
            db.session.commit()
    
    return app


if __name__ == '__main__':
    app = create_app(os.environ.get('FLASK_ENV', 'development'))
    app.run(debug=True, host='127.0.0.1', port=5000)
