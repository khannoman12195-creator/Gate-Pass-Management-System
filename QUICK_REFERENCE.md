# GPMS Quick Reference Guide

## 📋 System Overview

**Gate Pass Management System** - A complete web-based application for managing gate passes with QR verification.

---

## 🚀 Quick Start (5 minutes)

```bash
# 1. Activate virtual environment
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup database (one-time)
psql -U postgres
\i schema.sql

# 4. Run application
set FLASK_ENV=development
python app.py

# 5. Access at http://localhost:5000
```

---

## 👤 Default Accounts

```
Admin:
  Email: admin@gpms.com
  Password: admin123

Security Officer:
  Email: security01@gpms.com
  Password: security123
```

---

## 📂 Important Files

| File | Purpose |
|------|---------|
| `app.py` | Application entry point |
| `gpms/config.py` | Database & configuration |
| `gpms/models.py` | Database tables |
| `requirements.txt` | Python dependencies |
| `schema.sql` | Database initialization |
| `SETUP.md` | Detailed setup guide |
| `README.md` | Project documentation |

---

## 🗄️ Database Connection

Edit `gpms/config.py` line:

```python
SQLALCHEMY_DATABASE_URI = 'postgresql://gpms_user:gpms_pass_123@localhost:5432/gpms_db'
```

---

## 🌐 URL Routes

### Authentication
- `GET/POST /login` - Login page
- `GET/POST /register` - User registration
- `GET /logout` - Logout

### Admin
- `GET /admin/dashboard` - Admin dashboard
- `GET /admin/passes` - Manage passes
- `POST /admin/approve/<id>` - Approve pass
- `GET /admin/reports` - Daily/monthly reports
- `GET /admin/users` - User management

### Security
- `GET /security/dashboard` - Security dashboard
- `GET /security/check-in` - QR scanner
- `POST /security/check-in` - Process check-in
- `GET /security/check-out` - Checkout list
- `GET /security/inside` - Currently inside

### User
- `GET /user/dashboard` - User dashboard
- `GET/POST /user/request-pass` - Request form
- `GET /user/passes` - My passes
- `GET /user/profile` - User profile

---

## 📊 Database Tables

### users
```sql
id, username, email, password, full_name, phone
role, department_id, is_active, is_admin
created_at, updated_at
```

### gate_passes
```sql
id, user_id, approved_by, pass_type, purpose
visit_date, check_in_time, check_out_time
status, qr_code_path, created_at, updated_at
```

### departments
```sql
id, name, description, created_at
```

### logs
```sql
id, pass_id, user_id, security_officer_id
log_type, description, remarks, created_at
```

---

## 🎯 Pass Status Flow

```
pending → approved → checked_in → checked_out
                ↓
            rejected
```

---

## 👥 User Roles

| Role | Can Do |
|------|--------|
| **Admin** | Approve/reject passes, manage users, view reports |
| **Security** | Scan QR codes, check-in/out, view logs |
| **Employee** | Request passes, view own passes, download QR |

---

## 🔧 Environment Setup

### Windows
```bash
# Create venv
python -m venv venv

# Activate venv
venv\Scripts\activate

# Set env vars
set FLASK_ENV=development
set FLASK_APP=app.py
```

### macOS/Linux
```bash
# Create venv
python3 -m venv venv

# Activate venv
source venv/bin/activate

# Set env vars
export FLASK_ENV=development
export FLASK_APP=app.py
```

---

## 🐛 Common Issues & Solutions

**Port 5000 in use**
```bash
flask run --port 5001
```

**Database not found**
```bash
psql -U postgres
\i schema.sql
```

**Module not found**
```bash
pip install -r requirements.txt
```

**QR codes not generating**
- Check: `gpms/static/qr_codes/` exists
- Ensure write permissions

**Can't login**
- Clear browser cache/cookies
- Verify user exists in database

---

## 📦 Dependencies

| Package | Version | Used For |
|---------|---------|----------|
| Flask | 2.3.3 | Web framework |
| Flask-Login | 0.6.2 | Authentication |
| Flask-SQLAlchemy | 3.0.5 | Database ORM |
| SQLAlchemy | 2.0 | SQL toolkit |
| WTForms | 3.0.1 | Form validation |
| psycopg2-binary | 2.9.7 | PostgreSQL driver |
| qrcode | 7.4.2 | QR generation |
| Pillow | 10.0.0 | Image handling |

---

## 📊 Dashboard Stats

### Admin Dashboard
- Total/Pending/Approved/Rejected passes
- User count by role
- 7-day activity chart
- Pass type distribution
- Currently inside count

### Security Dashboard
- Approved today
- Checked-in today
- Checked-out today
- Currently inside count

### User Dashboard
- Total requests
- Pending requests
- Approved today
- Checked-in today

---

## 🔒 Security Notes

- ✅ Session timeout: 24 hours
- ✅ CSRF protection on all forms
- ✅ Role-based access control
- ✅ Input validation
- ✅ No plain text transmission (use HTTPS in production)

---

## 🚢 Production Deployment

1. Change config to `ProductionConfig`
2. Set strong `SECRET_KEY`
3. Update database URI
4. Use HTTPS
5. Run with Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:8000 gpms.app:app
   ```

---

## 📱 File Locations

```
gpms/
├── app.py              Flask factory
├── config.py           Database config
├── models.py           ORM models
├── forms.py            WTForms
├── routes/
│   ├── auth_routes.py
│   ├── admin_routes.py
│   ├── security_routes.py
│   └── user_routes.py
├── templates/          HTML files
│   ├── admin/          (11 files)
│   ├── security/       (4 files)
│   └── user/           (8 files)
└── static/
    ├── css/style.css   Global styles
    ├── js/main.js      JavaScript utilities
    └── qr_codes/       Generated QR codes
```

---

## 🎯 Key Features

✅ Role-based access  
✅ QR code security  
✅ Real-time dashboard  
✅ Activity logging  
✅ PDF reports  
✅ CSV export  
✅ Responsive design  
✅ Mobile-friendly  

---

## 📞 Support

- **Setup Issues**: See SETUP.md
- **Features Help**: See README.md
- **Code Questions**: Check docstrings in code

---

## ✅ Verification Checklist

- [ ] Venv activated
- [ ] Dependencies installed
- [ ] Database created
- [ ] Config.py updated
- [ ] App runs without errors
- [ ] Can login
- [ ] Dashboard loads
- [ ] QR codes generate
- [ ] Check-in works
- [ ] Reports display

---

*Version 1.0 - Ready for Production*
