-- Create database
CREATE DATABASE kcoduyxv_attendance_db;

-- Connect to database
\c attendance_db;

-- Create tables
CREATE TABLE staff (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    identity_card VARCHAR(50) UNIQUE NOT NULL,
    daily_salary DECIMAL(10,2) NOT NULL,
    face_encoding TEXT,
    photo_path VARCHAR(200),
    payment_preference VARCHAR(10) DEFAULT 'daily',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE attendance (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id),
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    check_in TIMESTAMP,
    check_out TIMESTAMP,
    work_hours DECIMAL(4,2),
    is_verified BOOLEAN DEFAULT FALSE,
    verification_method VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(staff_id, date)
);

CREATE TABLE meal_deductions (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id),
    date DATE NOT NULL DEFAULT CURRENT_DATE,
    meal_taken BOOLEAN DEFAULT FALSE,
    meal_cost DECIMAL(10,2) DEFAULT 5.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id),
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    total_days INTEGER,
    total_salary DECIMAL(10,2),
    total_meal_deductions DECIMAL(10,2) DEFAULT 0.00,
    net_amount DECIMAL(10,2),
    payment_date DATE,
    is_paid BOOLEAN DEFAULT FALSE,
    payment_method VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE random_checks (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id),
    check_time TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_present BOOLEAN,
    location VARCHAR(100),
    verified_by VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
-- Shifts and Schedule Management
CREATE TABLE shifts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    shift_type VARCHAR(20) DEFAULT 'regular',  -- 'regular', 'night', 'flexible'
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE staff_shifts (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    shift_id INTEGER REFERENCES shifts(id),
    start_date DATE NOT NULL,
    end_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(staff_id, shift_id, start_date)
);

CREATE TABLE attendance_details (
    id SERIAL PRIMARY KEY,
    attendance_id INTEGER REFERENCES attendance(id) ON DELETE CASCADE,
    shift_id INTEGER REFERENCES shifts(id),
    check_in_time TIMESTAMP,
    check_out_time TIMESTAMP,
    scheduled_start TIME,
    scheduled_end TIME,
    tardiness_minutes INTEGER DEFAULT 0,  -- Minutes late to work
    early_departure_minutes INTEGER DEFAULT 0,  -- Minutes left early
    absence BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) DEFAULT 'present',  -- 'present', 'absent', 'late', 'early_departure', 'partial'
    actual_work_hours DECIMAL(4,2),
    overtime_hours DECIMAL(4,2) DEFAULT 0,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Geolocation and Zone Management
CREATE TABLE geolocation_zones (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    radius_meters INTEGER NOT NULL DEFAULT 100,  -- Radius in meters
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE authorized_zones (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    zone_id INTEGER REFERENCES geolocation_zones(id),
    is_authorized BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(staff_id, zone_id)
);

CREATE TABLE geolocation_checks (
    id SERIAL PRIMARY KEY,
    attendance_id INTEGER REFERENCES attendance(id) ON DELETE CASCADE,
    staff_id INTEGER REFERENCES staff(id),
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    zone_id INTEGER REFERENCES geolocation_zones(id),
    distance_from_zone_meters DECIMAL(10,2),
    is_within_zone BOOLEAN DEFAULT FALSE,
    check_type VARCHAR(20) DEFAULT 'check_in',  -- 'check_in', 'check_out', 'random_check'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_attendance_date ON attendance(date);
CREATE INDEX idx_attendance_staff_date ON attendance(staff_id, date);
CREATE INDEX idx_staff_identity ON staff(identity_card);
CREATE INDEX idx_meal_deductions_staff_date ON meal_deductions(staff_id, date);
CREATE INDEX idx_payments_staff_period ON payments(staff_id, period_start, period_end);
CREATE INDEX idx_random_checks_staff_time ON random_checks(staff_id, check_time);
CREATE INDEX idx_staff_shifts ON staff_shifts(staff_id, start_date);
CREATE INDEX idx_attendance_details_attendance ON attendance_details(attendance_id);
CREATE INDEX idx_geolocation_zones_active ON geolocation_zones(is_active);
CREATE INDEX idx_authorized_zones_staff ON authorized_zones(staff_id);
CREATE INDEX idx_geolocation_checks_attendance ON geolocation_checks(attendance_id);
CREATE INDEX idx_geolocation_checks_staff ON geolocation_checks(staff_id, created_at);

-- User Roles and Permissions Management
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,  -- 'admin', 'hr', 'supervisor', 'employee'
    description TEXT,
    permissions JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE staff_roles (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    role_id INTEGER REFERENCES roles(id),
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE(staff_id, role_id)
);

-- Leave and Permissions Management
CREATE TABLE leaves (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    leave_type VARCHAR(50) NOT NULL,  -- 'paid', 'unpaid', 'sick', 'maternity', 'special'
    reason TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    requested_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',  -- 'pending', 'approved', 'rejected', 'cancelled'
    approved_by INTEGER REFERENCES staff(id),
    approval_date TIMESTAMP,
    approval_note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE special_permissions (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    permission_type VARCHAR(50) NOT NULL,  -- 'late_arrival', 'early_departure', 'work_from_home'
    reason TEXT,
    date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    requested_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',  -- 'pending', 'approved', 'rejected'
    approved_by INTEGER REFERENCES staff(id),
    approval_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Offline Mode Management
CREATE TABLE offline_records (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    check_in TIMESTAMP,
    check_out TIMESTAMP,
    recorded_date DATE NOT NULL,  -- Actual date of check-in
    submission_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- When submitted offline
    synced BOOLEAN DEFAULT FALSE,
    synced_date TIMESTAMP,
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    sync_status VARCHAR(20) DEFAULT 'pending',  -- 'pending', 'synced', 'conflict', 'failed'
    sync_note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Notifications and Alerts
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE,
    notification_type VARCHAR(50) NOT NULL,  -- 'tardiness', 'absence', 'random_check', 'leave_approval'
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    related_record_type VARCHAR(50),  -- 'attendance', 'leave', 'random_check'
    related_record_id INTEGER,
    channels JSONB DEFAULT '{"in_app": true, "email": false, "sms": false}',
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE notification_preferences (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id) ON DELETE CASCADE UNIQUE,
    email VARCHAR(100),
    phone VARCHAR(20),
    enable_tardiness_notification BOOLEAN DEFAULT TRUE,
    enable_absence_notification BOOLEAN DEFAULT TRUE,
    enable_random_check_notification BOOLEAN DEFAULT TRUE,
    enable_leave_approval_notification BOOLEAN DEFAULT TRUE,
    preferred_channels JSONB DEFAULT '{"in_app": true, "email": false, "sms": false}',
    quiet_hours_start TIME,
    quiet_hours_end TIME,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Authentication tables
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    staff_id INTEGER REFERENCES staff(id),
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT FALSE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

CREATE TABLE activation_tokens (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE otp_tokens (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    otp_code VARCHAR(6) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Additional indexes for new tables
CREATE INDEX idx_leaves_staff_status ON leaves(staff_id, status);
CREATE INDEX idx_leaves_date_range ON leaves(start_date, end_date);
CREATE INDEX idx_special_permissions_staff ON special_permissions(staff_id, date);
CREATE INDEX idx_offline_records_status ON offline_records(staff_id, sync_status);
CREATE INDEX idx_offline_records_dates ON offline_records(recorded_date, submission_date);
CREATE INDEX idx_notifications_staff_read ON notifications(staff_id, is_read);
CREATE INDEX idx_notifications_created ON notifications(created_at);
CREATE INDEX idx_staff_roles ON staff_roles(staff_id, role_id);
CREATE INDEX idx_roles_name ON roles(name);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_activation_tokens_token ON activation_tokens(token);
CREATE INDEX idx_activation_tokens_user ON activation_tokens(user_id, is_used);
CREATE INDEX idx_otp_tokens_user ON otp_tokens(user_id, is_used);