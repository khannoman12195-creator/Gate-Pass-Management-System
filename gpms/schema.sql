-- =============================================================
-- Gate Pass Management System (GPMS)
-- PostgreSQL Database Schema
-- =============================================================

-- Create user for the application
CREATE USER gpms_user WITH PASSWORD 'gpms_pass_123';
ALTER ROLE gpms_user SET client_encoding TO 'utf8';
ALTER ROLE gpms_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE gpms_user SET default_transaction_deferrable TO on;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO gpms_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO gpms_user;
GRANT ALL PRIVILEGES ON DATABASE gpms_db TO gpms_user;

-- =============================================================
-- DEPARTMENTS TABLE
-- =============================================================
CREATE TABLE departments (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for departments
CREATE INDEX idx_dept_name ON departments(name);

-- =============================================================
-- USERS TABLE (Unified for all roles)
-- =============================================================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    
    -- Role: admin, security, employee, visitor, student
    role VARCHAR(50) NOT NULL DEFAULT 'employee',
    
    -- Department/Organization affiliation
    department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
    
    -- Account status and management
    is_active BOOLEAN DEFAULT TRUE,
    is_admin BOOLEAN DEFAULT FALSE,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for users
CREATE INDEX idx_user_email ON users(email);
CREATE INDEX idx_user_username ON users(username);
CREATE INDEX idx_user_role ON users(role);
CREATE INDEX idx_user_department ON users(department_id);
CREATE INDEX idx_user_active ON users(is_active);

-- =============================================================
-- GATE_PASSES TABLE (Core business logic)
-- =============================================================
CREATE TABLE gate_passes (
    id SERIAL PRIMARY KEY,
    
    -- Relationship to requester
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    approved_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
    
    -- Pass Details
    pass_type VARCHAR(50) NOT NULL,  -- visitor, employee, student, contractor
    purpose VARCHAR(500) NOT NULL,
    
    -- Dates and Times
    visit_date DATE NOT NULL,
    check_in_time TIMESTAMP,
    check_out_time TIMESTAMP,
    
    -- Status: pending, approved, rejected, checked_in, checked_out
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    
    -- Approval details
    approval_remarks TEXT,
    rejection_reason TEXT,
    
    -- QR Code reference
    qr_code_path VARCHAR(500),
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for gate_passes
CREATE INDEX idx_pass_user ON gate_passes(user_id);
CREATE INDEX idx_pass_status ON gate_passes(status);
CREATE INDEX idx_pass_visit_date ON gate_passes(visit_date);
CREATE INDEX idx_pass_created ON gate_passes(created_at);
CREATE INDEX idx_pass_checkin ON gate_passes(check_in_time);
CREATE INDEX idx_pass_approved_by ON gate_passes(approved_by);

-- =============================================================
-- LOGS TABLE (Audit and Activity Tracking)
-- =============================================================
CREATE TABLE logs (
    id SERIAL PRIMARY KEY,
    
    -- Related entities
    pass_id INTEGER REFERENCES gate_passes(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    security_officer_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    
    -- Log Type: check_in, check_out, approval, rejection, cancellation
    log_type VARCHAR(50) NOT NULL,
    
    -- Details
    description TEXT,
    remarks TEXT,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for logs
CREATE INDEX idx_log_pass ON logs(pass_id);
CREATE INDEX idx_log_user ON logs(user_id);
CREATE INDEX idx_log_type ON logs(log_type);
CREATE INDEX idx_log_created ON logs(created_at);

-- =============================================================
-- DEFAULT DATA
-- =============================================================

-- Insert default departments
INSERT INTO departments (name, description) VALUES
    ('Human Resources', 'Human Resources Department'),
    ('Information Technology', 'IT and Technical Support'),
    ('Finance', 'Finance and Accounting'),
    ('Operations', 'Operations and Logistics'),
    ('Administration', 'General Administration');

-- Insert default admin user (email: admin@gpms.com, password: admin123)
INSERT INTO users (username, email, password, full_name, role, is_admin, is_active, department_id) VALUES
    ('admin', 'admin@gpms.com', 'admin123', 'System Administrator', 'admin', TRUE, TRUE, 1);

-- Insert default security staff (email: security01@gpms.com, password: security123)
INSERT INTO users (username, email, password, full_name, role, is_active, department_id) VALUES
    ('security01', 'security01@gpms.com', 'security123', 'Security Officer 1', 'security', TRUE, 1);

-- =============================================================
-- GRANT PERMISSIONS TO APPLICATION USER
-- =============================================================
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO gpms_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO gpms_user;
GRANT USAGE ON SCHEMA public TO gpms_user;

-- =============================================================
-- EOF
-- =============================================================

ALTER TABLE gate_passes ADD COLUMN expected_in TIME;
ALTER TABLE gate_passes ADD COLUMN expected_out TIME;
ALTER TABLE gate_passes ADD COLUMN approval_date TIMESTAMP;
ALTER TABLE gate_passes ADD COLUMN pass_code VARCHAR(20);