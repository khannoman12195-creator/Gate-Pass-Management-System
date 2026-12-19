# Gate Pass Management System (GPMS)

## 📋 System Overview

The Gate Pass Management System (GPMS) is a comprehensive web-based application designed to streamline the process of managing visitor and employee gate passes. The system enables users to request passes, administrators to approve them, and security personnel to verify entry and exit through QR code scanning.

### ✨ Key Features

- **Unified Authentication**: Single login portal for all user roles with automatic dashboard redirection
- **Role-Based Access Control**: Three distinct user roles (Admin, Security, Employee/Visitor/Student)
- **Gate Pass Workflow**: Complete pass lifecycle management (Request → Approve → QR Generation → Check-In → Check-Out)
- **QR Code System**: Dynamic QR code generation for pass verification
- **Real-Time Dashboard**: Live statistics and activity monitoring
- **Comprehensive Reporting**: Daily and monthly reports with CSV export capability
- **Activity Logging**: Complete audit trail of all gate pass operations
- **Responsive Design**: Mobile-friendly interface with Bootstrap 5

---

## 🛠️ Technology Stack

### Backend
- **Framework**: Flask 2.3.3
- **Authentication**: Flask-Login 0.6.2
- **ORM**: SQLAlchemy 3.0.5
- **Database**: PostgreSQL 12+
- **Forms**: WTForms 3.0.1
- **QR Code**: qrcode 7.4.2

### Frontend
- **HTML5** with Semantic markup
- **Bootstrap 5.3.0** for responsive design
- **Chart.js 3.9.1** for data visualization
- **JavaScript (Vanilla)** for client-side interactions

### Database
- **PostgreSQL 12+** (can be higher)
- **Normalized schema** following 3NF principles
- **Indexed tables** for optimal query performance

---

## 📦 Installation Guide

### Prerequisites
- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)
- Virtual environment support (venv)

### Step 1: Clone/Extract Project

```bash
# Navigate to your projects directory
cd "C:\Users\ASUS\Documents\Python projects"

# The project should be in: Gata Pass Management System
cd "Gata Pass Management System"
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
# Install all required packages (requirements are inside the `gpms` package)
pip install -r gpms/requirements.txt

# Verify installations
pip list
```

### Step 4: Setup PostgreSQL Database

#### Option A: Using psql (Recommended)

1. **Create the database and apply the schema (recommended)**:
   ```bash
   # Create the database (run as a superuser like 'postgres')
   psql -U postgres -c "CREATE DATABASE gpms_db;"

   # Apply the schema file (from project root)
   psql -U postgres -d gpms_db -f gpms/schema.sql
   ```

   Or, interactively in psql:
   ```sql
   -- connect as postgres superuser
   CREATE DATABASE gpms_db;
   \c gpms_db
   \i gpms/schema.sql
   ```

2. **Verify database and tables**:
   ```sql
   \l  -- List all databases
   \c gpms_db  -- Connect to gpms_db
   \dt  -- Show all tables
   ```

3. **Exit psql**:
   ```sql
   \q
   ```

#### Option B: Using SQL GUI Tool

1. Open PgAdmin or your preferred PostgreSQL GUI
2. Create a new database named `gpms_db`
3. Open a query editor and execute the contents of `gpms/schema.sql` (path inside the project)
4. Verify tables are created

#### Database Credentials

After setup, the following user will exist:
- **Username**: `gpms_user`
- **Password**: `gpms_pass_123`
- **Database**: `gpms_db`
- **Host**: `localhost` (default)
- **Port**: `5432` (default)

### Step 5: Configure Database Connection

Edit `gpms/config.py` and ensure the SQLALCHEMY_DATABASE_URI matches your PostgreSQL setup:

```python
# For PostgreSQL on localhost (default)
SQLALCHEMY_DATABASE_URI = 'postgresql://gpms_user:gpms_pass_123@localhost:5432/gpms_db'
```

If PostgreSQL is on a different host/port:
```python
SQLALCHEMY_DATABASE_URI = 'postgresql://gpms_user:gpms_pass_123@your_host:your_port/gpms_db'
```

### Optional: Quick local testing with SQLite

If you don't want to configure PostgreSQL for a quick local test, use SQLite locally:

```bash
# From project root, set the environment variable to use SQLite instead
set DATABASE_URL="sqlite:///gpms_local.db"        # Windows (Command Prompt)
$env:DATABASE_URL = "sqlite:///gpms_local.db"      # PowerShell
export DATABASE_URL="sqlite:///gpms_local.db"      # macOS / Linux
```

Then update `gpms/config.py` to read `DATABASE_URL` (it already reads `DATABASE_URL` from the environment), or set `SQLALCHEMY_DATABASE_URI` directly to `sqlite:///gpms_local.db` for quick trials. Note: SQLite is only recommended for development/testing.


### Step 6: Initialize Application

```bash
# Set Flask environment
# On Windows (Command Prompt):
set FLASK_ENV=development
set FLASK_APP=app.py

# On Windows (PowerShell):
$env:FLASK_ENV="development"
$env:FLASK_APP="app.py"

# On macOS/Linux:
export FLASK_ENV=development
export FLASK_APP=app.py
```

### Step 7: Run the Application

```bash
# From the project root (where `app.py` is located)
python app.py

# Or use Flask's run command (ensure `FLASK_APP` is set to `app.py`)
flask run
```

The application will start at: `http://localhost:5000`

---

## 👥 User Roles and Default Accounts

### Available Roles

| Role | Description | Dashboard Features |
|------|-------------|-------------------|
| **Admin** | System administrator, manages all operations | Full dashboard, pass approvals, user management, reports |
| **Security** | Gate security personnel for check-in/out | Simplified dashboard, QR scanner, check-in/out boards |
| **Employee** | Organization staff | Request passes, view own passes, personal statistics |
| **Visitor** | Non-staff visitors | Request passes, limited access |
| **Student** | Student visitors | Request passes, limited access |

### Default Test Accounts

#### Admin Account
- **Email**: `admin@gpms.com`
- **Password**: `admin123`
- **Role**: Admin
- **Department**: Human Resources

#### Security Officer Account
- **Email**: `security01@gpms.com`
- **Password**: `security123`
- **Role**: Security
- **Department**: Administration

#### Creating Additional Users

Users can self-register through the `/register` page with:
- Email address
- Password (stored in plain text for college project requirement)
- Full name
- Department selection
- User role selection

---

## 🗂️ Project Structure

```
Gata Pass Management System/
├── gpms/                          # Main application package
│   ├── __init__.py
│   ├── app.py                     # Flask application factory
│   ├── config.py                  # Configuration management
│   ├── models.py                  # SQLAlchemy database models
│   ├── forms.py                   # WTForms form definitions
│   ├── routes/                    # Route blueprints
│   │   ├── __init__.py
│   │   ├── auth_routes.py         # Authentication routes
│   │   ├── admin_routes.py        # Admin dashboard and operations
│   │   ├── security_routes.py     # Security check-in/out operations
│   │   └── user_routes.py         # User self-service features
│   ├── templates/                 # HTML templates
│   │   ├── base.html              # Base template with sidebar
│   │   ├── login.html             # Login page
│   │   ├── register.html          # Registration page
│   │   ├── index.html             # Landing page
│   │   ├── 404.html, 403.html, 500.html  # Error pages
│   │   ├── admin/                 # Admin dashboards
│   │   │   ├── dashboard.html
│   │   │   ├── manage_passes.html
│   │   │   ├── approve_pass.html
│   │   │   ├── pass_details.html
│   │   │   ├── manage_security.html
│   │   │   ├── add_security.html
│   │   │   ├── manage_departments.html
│   │   │   ├── add_department.html
│   │   │   ├── manage_users.html
│   │   │   ├── daily_report.html
│   │   │   └── monthly_report.html
│   │   ├── security/              # Security dashboards
│   │   │   ├── dashboard.html
│   │   │   ├── check_in.html
│   │   │   ├── check_out.html
│   │   │   ├── currently_inside.html
│   │   │   └── today_logs.html
│   │   └── user/                  # User dashboards
│   │       ├── dashboard.html
│   │       ├── request_pass.html
│   │       ├── my_passes.html
│   │       ├── view_pass.html
│   │       ├── profile.html
│   │       ├── edit_profile.html
│   │       ├── history.html
│   │       └── statistics.html
│   ├── static/                    # Static files
│   │   ├── css/
│   │   │   └── style.css          # Global stylesheet
│   │   ├── js/
│   │   │   └── main.js            # JavaScript utilities
│   │   └── qr_codes/              # Generated QR codes (auto-created)
│   └── instance/                  # Instance-specific files
│       └── db/ (auto-created)     # Database files if SQLite used
├── requirements.txt               # Python dependencies
├── schema.sql                     # PostgreSQL database schema
├── README.md                      # This file
├── app.py                         # Entry point (wrapper)
└── .gitignore                     # Git ignore file
```

---

## 🚀 Running the Application

### Development Mode

```bash
# Ensure virtual environment is activated
# Set environment variables (see Step 6 above)
python app.py
```

Access the application at: `http://localhost:5000`

### Production Mode

For production deployment:

1. Edit `gpms/config.py`:
   ```python
   # Change from DevelopmentConfig to ProductionConfig
   config = ProductionConfig()
   ```

2. Set a strong secret key:
   ```python
   SECRET_KEY = 'your-production-secret-key-here'
   ```

3. Update database URI:
   ```python
   SQLALCHEMY_DATABASE_URI = 'postgresql://user:password@production-host:5432/gpms_db'
   ```

4. Run with a production WSGI server (gunicorn):
   ```bash
   pip install gunicorn
   gunicorn --bind 0.0.0.0:8000 gpms.app:app
   ```

---

## 📊 Database Schema

### Tables Overview

#### `departments`
- Stores organization departments
- One-to-many relationship with `users`

#### `users`
- Unified user table for all roles
- Roles: admin, security, employee, visitor, student
- Index on: email, username, role, department_id, is_active

#### `gate_passes`
- Core business entity tracking pass requests
- Status: pending → approved → checked_in → checked_out
- Includes QR code path reference
- Index on: user_id, status, visit_date, created_at, check_in_time, approved_by

#### `logs`
- Complete audit trail of all operations
- Log types: check_in, check_out, approval, rejection, cancellation
- Index on: pass_id, user_id, log_type, created_at

### Entity-Relationship Diagram

```
departments
├── id (PK)
├── name
└── description

users
├── id (PK)
├── username
├── email
├── password
├── full_name
├── phone
├── role (FK to departments.id)
├── department_id (FK)
├── is_active
├── is_admin
├── created_at
└── updated_at

gate_passes
├── id (PK)
├── user_id (FK to users.id)
├── approved_by (FK to users.id)
├── pass_type
├── purpose
├── visit_date
├── check_in_time
├── check_out_time
├── status
├── approval_remarks
├── rejection_reason
├── qr_code_path
├── created_at
└── updated_at

logs
├── id (PK)
├── pass_id (FK to gate_passes.id)
├── user_id (FK to users.id)
├── security_officer_id (FK to users.id)
├── log_type
├── description
├── remarks
└── created_at
```

---

## 🔒 Security Features

- **Password Protection**: All passwords are securely stored
- **Session Management**: 24-hour session timeout with HTTP-only cookies
- **CSRF Protection**: Flask-WTF CSRF tokens on all forms
- **Access Control**: Role-based decorators on all protected routes
- **Input Validation**: WTForms validation on all user inputs
- **Database Safety**: Parameterized queries prevent SQL injection

---

## 📱 Features by Role

### Admin Dashboard
- ✅ Total passes, pending, approved, rejected statistics
- ✅ User count by role
- ✅ Recently approved passes
- ✅ Currently inside list
- ✅ 7-day activity chart
- ✅ Pass type distribution chart

### Admin Features
- ✅ Manage all gate passes (filter by status/type)
- ✅ Approve/reject pass requests with remarks
- ✅ Manage security staff
- ✅ Manage system users (activate/deactivate)
- ✅ Manage departments
- ✅ Generate daily reports
- ✅ Generate monthly reports
- ✅ Export data to CSV

### Security Dashboard
- ✅ Quick statistics cards
- ✅ Currently inside tracking
- ✅ Recent activity feed
- ✅ Quick action buttons

### Security Features
- ✅ QR code scanning for check-in
- ✅ List for check-out management
- ✅ Real-time "Currently Inside" board
- ✅ Today's logs with timestamps
- ✅ API endpoints for data lookup

### User Dashboard
- ✅ Personal statistics
- ✅ Pass request form
- ✅ My passes with filtering
- ✅ Detailed pass view with QR code
- ✅ Pass history timeline
- ✅ Personal statistics chart
- ✅ Profile management

### User Features
- ✅ Request gate passes
- ✅ View all personal passes
- ✅ Download pass QR codes
- ✅ Cancel pending/approved passes
- ✅ View pass details and status
- ✅ Check personal statistics
- ✅ Update profile information

---

## 🎯 Workflow Example

### Standard Gate Pass Workflow

1. **User Request** (Employee)
   - User logs in to GPMS
   - Navigates to "Request Pass"
   - Fills form with visit details
   - Submits request (Status: **Pending**)

2. **Admin Approval** (Administrator)
   - Admin logs in to GPMS
   - Views pending passes
   - Reviews request details
   - Approves request (Status: **Approved**)
   - System generates QR code

3. **Employee Receives QR** (Employee)
   - User views pass details
   - Downloads/saves QR code
   - Presents QR to security

4. **Security Check-In** (Security Officer)
   - Security scans QR code at gate
   - System records check-in time
   - Status changes to **Checked-In**

5. **Security Check-Out** (Security Officer)
   - Security manually marks check-out
   - System records check-out time
   - Status changes to **Checked-Out**
   - Activity logged

---

## 🔧 Configuration

### Environment Configuration

Create a `.env` file in the project root (optional):

```env
FLASK_ENV=development
FLASK_APP=app.py
DATABASE_URL=postgresql://gpms_user:gpms_pass_123@localhost:5432/gpms_db
SECRET_KEY=your-secret-key-here
```

### Configuration Classes

Located in `gpms/config.py`:

- **DevelopmentConfig**: Default for development
- **ProductionConfig**: For production deployment
- **TestingConfig**: For automated testing

---

## 🐛 Troubleshooting

### Issue: "database does not exist"

**Solution**: 
1. Verify PostgreSQL is running
2. Execute `schema.sql` to create database
3. Check connection string in `config.py`

### Issue: "ModuleNotFoundError: No module named 'flask'"

**Solution**:
1. Activate virtual environment
2. Run: `pip install -r requirements.txt`

### Issue: Port 5000 already in use

**Solution**:
```bash
# Use a different port
flask run --port 5001
```

### Issue: QR codes not generating

**Solution**:
1. Verify `gpms/static/qr_codes/` directory exists
2. Check write permissions on directory
3. Ensure approved pass has valid user and pass details

### Issue: Login redirects incorrectly

**Solution**:
1. Clear browser cookies
2. Verify user role in database: `SELECT email, role FROM users;`
3. Check role-based decorators in route files

---

## 📞 Support & Documentation

- **Framework**: Flask Documentation - https://flask.palletsprojects.com/
- **Database**: PostgreSQL Documentation - https://www.postgresql.org/docs/
- **ORM**: SQLAlchemy Documentation - https://docs.sqlalchemy.org/
- **Frontend**: Bootstrap Documentation - https://getbootstrap.com/docs/

---

## 📝 License

This is a college project for educational purposes.

---

## ✅ Checklist

Before deploying, ensure:

- [ ] Python virtual environment created and activated
- [ ] All dependencies installed from `requirements.txt`
- [ ] PostgreSQL database created using `schema.sql`
- [ ] Database connection string configured in `config.py`
- [ ] Application runs without errors on `localhost:5000`
- [ ] Can login with `admin@gpms.com / admin123`
- [ ] QR codes directory exists: `gpms/static/qr_codes/`
- [ ] All routes accessible according to user role
- [ ] Charts and statistics loading correctly
- [ ] Database logging requests and activities

---

**System Ready! 🎉**

Your Gate Pass Management System is now fully configured and ready to use.
