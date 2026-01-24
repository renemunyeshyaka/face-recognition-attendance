from datetime import datetime, time, date
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import JSON

db = SQLAlchemy()

class Staff(db.Model):
    __tablename__ = 'staff'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    identity_card = db.Column(db.String(50), unique=True, nullable=False)
    daily_salary = db.Column(db.Float, nullable=False)
    face_encoding = db.Column(db.Text)  # Store as JSON string
    photo_path = db.Column(db.String(200))
    payment_preference = db.Column(db.String(10), default='daily')  # daily, weekly, 15days, or monthly
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    attendances = db.relationship('Attendance', backref='staff', lazy=True)
    payments = db.relationship('Payment', backref='staff', lazy=True)
    meal_deductions = db.relationship('MealDeduction', backref='staff', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'phone': self.phone,
            'identity_card': self.identity_card,
            'daily_salary': self.daily_salary,
            'payment_preference': self.payment_preference,
            'is_active': self.is_active
        }

class Attendance(db.Model):
    __tablename__ = 'attendance'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    check_in = db.Column(db.DateTime)
    check_out = db.Column(db.DateTime)
    work_hours = db.Column(db.Float)
    is_verified = db.Column(db.Boolean, default=False)
    verification_method = db.Column(db.String(20))  # 'scheduled', 'random', 'manual'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('staff_id', 'date'),)

class MealDeduction(db.Model):
    __tablename__ = 'meal_deductions'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    meal_taken = db.Column(db.Boolean, default=False)
    meal_cost = db.Column(db.Float, default=5.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    total_days = db.Column(db.Integer)
    total_salary = db.Column(db.Float)
    total_meal_deductions = db.Column(db.Float, default=0.0)
    net_amount = db.Column(db.Float)
    payment_date = db.Column(db.Date)
    is_paid = db.Column(db.Boolean, default=False)
    payment_method = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class RandomCheck(db.Model):
    __tablename__ = 'random_checks'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    check_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    is_present = db.Column(db.Boolean)
    location = db.Column(db.String(100))
    verified_by = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ===== SCHEDULE & SHIFTS MANAGEMENT =====
class Shift(db.Model):
    __tablename__ = 'shifts'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    shift_type = db.Column(db.String(20), default='regular')  # 'regular', 'night', 'flexible'
    description = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    staff_shifts = db.relationship('StaffShift', backref='shift', lazy=True, cascade='all, delete-orphan')
    attendance_details = db.relationship('AttendanceDetail', backref='shift', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'start_time': str(self.start_time),
            'end_time': str(self.end_time),
            'shift_type': self.shift_type,
            'description': self.description,
            'is_active': self.is_active
        }

class StaffShift(db.Model):
    __tablename__ = 'staff_shifts'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    shift_id = db.Column(db.Integer, db.ForeignKey('shifts.id'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('staff_id', 'shift_id', 'start_date'),)
    
    staff = db.relationship('Staff', backref='shifts')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'shift_id': self.shift_id,
            'shift_name': self.shift.name,
            'start_date': str(self.start_date),
            'end_date': str(self.end_date) if self.end_date else None,
            'is_active': self.is_active
        }

class AttendanceDetail(db.Model):
    __tablename__ = 'attendance_details'
    
    id = db.Column(db.Integer, primary_key=True)
    attendance_id = db.Column(db.Integer, db.ForeignKey('attendance.id'), nullable=False)
    shift_id = db.Column(db.Integer, db.ForeignKey('shifts.id'))
    check_in_time = db.Column(db.DateTime)
    check_out_time = db.Column(db.DateTime)
    scheduled_start = db.Column(db.Time)
    scheduled_end = db.Column(db.Time)
    tardiness_minutes = db.Column(db.Integer, default=0)  # Minutes late to work
    early_departure_minutes = db.Column(db.Integer, default=0)  # Minutes left early
    absence = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='present')  # 'present', 'absent', 'late', 'early_departure', 'partial'
    actual_work_hours = db.Column(db.Float)
    overtime_hours = db.Column(db.Float, default=0)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    attendance = db.relationship('Attendance', backref='details')
    
    def to_dict(self):
        return {
            'id': self.id,
            'attendance_id': self.attendance_id,
            'shift_id': self.shift_id,
            'check_in_time': str(self.check_in_time) if self.check_in_time else None,
            'check_out_time': str(self.check_out_time) if self.check_out_time else None,
            'scheduled_start': str(self.scheduled_start) if self.scheduled_start else None,
            'scheduled_end': str(self.scheduled_end) if self.scheduled_end else None,
            'tardiness_minutes': self.tardiness_minutes,
            'early_departure_minutes': self.early_departure_minutes,
            'absence': self.absence,
            'status': self.status,
            'actual_work_hours': self.actual_work_hours,
            'overtime_hours': self.overtime_hours,
            'is_verified': self.is_verified
        }

# ===== GEOLOCATION & ZONE MANAGEMENT =====
class GeolocationZone(db.Model):
    __tablename__ = 'geolocation_zones'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(500))
    latitude = db.Column(db.Numeric(10, 8), nullable=False)
    longitude = db.Column(db.Numeric(11, 8), nullable=False)
    radius_meters = db.Column(db.Integer, default=100)  # Radius in meters
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    authorized_zones = db.relationship('AuthorizedZone', backref='zone', lazy=True, cascade='all, delete-orphan')
    geolocation_checks = db.relationship('GeolocationCheck', backref='zone', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
            'radius_meters': self.radius_meters,
            'is_active': self.is_active
        }

class AuthorizedZone(db.Model):
    __tablename__ = 'authorized_zones'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    zone_id = db.Column(db.Integer, db.ForeignKey('geolocation_zones.id'), nullable=False)
    is_authorized = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('staff_id', 'zone_id'),)
    
    staff = db.relationship('Staff', backref='authorized_zones')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'zone_id': self.zone_id,
            'zone_name': self.zone.name,
            'is_authorized': self.is_authorized
        }

class GeolocationCheck(db.Model):
    __tablename__ = 'geolocation_checks'
    
    id = db.Column(db.Integer, primary_key=True)
    attendance_id = db.Column(db.Integer, db.ForeignKey('attendance.id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    latitude = db.Column(db.Numeric(10, 8), nullable=False)
    longitude = db.Column(db.Numeric(11, 8), nullable=False)
    zone_id = db.Column(db.Integer, db.ForeignKey('geolocation_zones.id'))
    distance_from_zone_meters = db.Column(db.Numeric(10, 2))
    is_within_zone = db.Column(db.Boolean, default=False)
    check_type = db.Column(db.String(20), default='check_in')  # 'check_in', 'check_out', 'random_check'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    attendance = db.relationship('Attendance', backref='geolocation_checks')
    staff = db.relationship('Staff', backref='geolocation_checks')
    
    def to_dict(self):
        return {
            'id': self.id,
            'attendance_id': self.attendance_id,
            'staff_id': self.staff_id,
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
            'zone_id': self.zone_id,
            'distance_from_zone_meters': float(self.distance_from_zone_meters) if self.distance_from_zone_meters else None,
            'is_within_zone': self.is_within_zone,
            'check_type': self.check_type,
            'created_at': str(self.created_at)
        }

# ===== USER ROLES & PERMISSIONS =====
class Role(db.Model):
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)  # 'admin', 'hr', 'supervisor', 'employee'
    description = db.Column(db.String(200))
    permissions = db.Column(JSON, default={})  # Store permissions as JSON
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    staff_roles = db.relationship('StaffRole', backref='role', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': self.permissions,
            'is_active': self.is_active
        }

class StaffRole(db.Model):
    __tablename__ = 'staff_roles'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    assigned_date = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    __table_args__ = (db.UniqueConstraint('staff_id', 'role_id'),)
    
    staff = db.relationship('Staff', backref='roles')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'role_id': self.role_id,
            'role_name': self.role.name,
            'assigned_date': str(self.assigned_date),
            'is_active': self.is_active
        }

# ===== LEAVE & PERMISSIONS MANAGEMENT =====
class Leave(db.Model):
    __tablename__ = 'leaves'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    leave_type = db.Column(db.String(50), nullable=False)  # 'paid', 'unpaid', 'sick', 'maternity', 'special'
    reason = db.Column(db.String(500))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    requested_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected', 'cancelled'
    approved_by = db.Column(db.Integer, db.ForeignKey('staff.id'))  # Supervisor/HR ID
    approval_date = db.Column(db.DateTime)
    approval_note = db.Column(db.String(500))
    
    staff = db.relationship('Staff', foreign_keys=[staff_id], backref='leaves')
    approver = db.relationship('Staff', foreign_keys=[approved_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'staff_name': self.staff.first_name + ' ' + self.staff.last_name,
            'leave_type': self.leave_type,
            'reason': self.reason,
            'start_date': str(self.start_date),
            'end_date': str(self.end_date),
            'requested_date': str(self.requested_date),
            'status': self.status,
            'approved_by': self.approved_by,
            'approval_date': str(self.approval_date) if self.approval_date else None,
            'approval_note': self.approval_note
        }

class SpecialPermission(db.Model):
    __tablename__ = 'special_permissions'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    permission_type = db.Column(db.String(50), nullable=False)  # 'late_arrival', 'early_departure', 'work_from_home'
    reason = db.Column(db.String(500))
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    requested_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected'
    approved_by = db.Column(db.Integer, db.ForeignKey('staff.id'))
    approval_date = db.Column(db.DateTime)
    
    staff = db.relationship('Staff', foreign_keys=[staff_id], backref='special_permissions')
    approver = db.relationship('Staff', foreign_keys=[approved_by])
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'permission_type': self.permission_type,
            'reason': self.reason,
            'date': str(self.date),
            'start_time': str(self.start_time) if self.start_time else None,
            'end_time': str(self.end_time) if self.end_time else None,
            'status': self.status,
            'approved_by': self.approved_by
        }

# ===== OFFLINE MODE MANAGEMENT =====
class OfflineRecord(db.Model):
    __tablename__ = 'offline_records'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    check_in = db.Column(db.DateTime)
    check_out = db.Column(db.DateTime)
    recorded_date = db.Column(db.Date, nullable=False)  # Actual date of check-in
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)  # When submitted offline
    synced = db.Column(db.Boolean, default=False)
    synced_date = db.Column(db.DateTime)  # When synced to main DB
    latitude = db.Column(db.Numeric(10, 8))
    longitude = db.Column(db.Numeric(11, 8))
    sync_status = db.Column(db.String(20), default='pending')  # 'pending', 'synced', 'conflict', 'failed'
    sync_note = db.Column(db.String(500))  # Notes about sync issues
    
    staff = db.relationship('Staff', backref='offline_records')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'check_in': str(self.check_in) if self.check_in else None,
            'check_out': str(self.check_out) if self.check_out else None,
            'recorded_date': str(self.recorded_date),
            'submission_date': str(self.submission_date),
            'synced': self.synced,
            'synced_date': str(self.synced_date) if self.synced_date else None,
            'sync_status': self.sync_status
        }

# ===== NOTIFICATIONS & ALERTS =====
class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    notification_type = db.Column(db.String(50), nullable=False)  # 'tardiness', 'absence', 'random_check', 'leave_approval'
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.String(1000), nullable=False)
    related_record_type = db.Column(db.String(50))  # 'attendance', 'leave', 'random_check'
    related_record_id = db.Column(db.Integer)  # ID of related record
    channels = db.Column(JSON, default={'in_app': True, 'email': False, 'sms': False})
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    staff = db.relationship('Staff', backref='notifications')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'notification_type': self.notification_type,
            'title': self.title,
            'message': self.message,
            'channels': self.channels,
            'is_read': self.is_read,
            'created_at': str(self.created_at)
        }

class NotificationPreference(db.Model):
    __tablename__ = 'notification_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False, unique=True)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    enable_tardiness_notification = db.Column(db.Boolean, default=True)
    enable_absence_notification = db.Column(db.Boolean, default=True)
    enable_random_check_notification = db.Column(db.Boolean, default=True)
    enable_leave_approval_notification = db.Column(db.Boolean, default=True)
    preferred_channels = db.Column(JSON, default={'in_app': True, 'email': False, 'sms': False})
    quiet_hours_start = db.Column(db.Time)  # e.g., 22:00 - no notifications after this
    quiet_hours_end = db.Column(db.Time)  # e.g., 08:00 - resume notifications after this
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    staff = db.relationship('Staff', backref='notification_preference', uselist=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'email': self.email,
            'phone': self.phone,
            'enable_tardiness_notification': self.enable_tardiness_notification,
            'enable_absence_notification': self.enable_absence_notification,
            'enable_random_check_notification': self.enable_random_check_notification,
            'enable_leave_approval_notification': self.enable_leave_approval_notification,
            'preferred_channels': self.preferred_channels,
            'quiet_hours_start': str(self.quiet_hours_start) if self.quiet_hours_start else None,
            'quiet_hours_end': str(self.quiet_hours_end) if self.quiet_hours_end else None
        }

class User(db.Model):
    """User accounts for system authentication (Admin, HR, Supervisor, Employee)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=True)  # Link to staff record
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=False)  # Activated after email verification
    is_verified = db.Column(db.Boolean, default=False)  # Email verified
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    staff = db.relationship('Staff', backref='user_account', lazy=True)
    activation_tokens = db.relationship('ActivationToken', backref='user', lazy=True, cascade='all, delete-orphan')
    otp_tokens = db.relationship('OTPToken', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'staff_id': self.staff_id,
            'email': self.email,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class ActivationToken(db.Model):
    """Email activation tokens for user signup verification"""
    __tablename__ = 'activation_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token = db.Column(db.String(255), unique=True, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'expires_at': self.expires_at.isoformat(),
            'is_used': self.is_used,
            'created_at': self.created_at.isoformat()
        }

class OTPToken(db.Model):
    """OTP tokens for two-factor authentication during login"""
    __tablename__ = 'otp_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    otp_code = db.Column(db.String(6), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    is_used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'expires_at': self.expires_at.isoformat(),
            'is_used': self.is_used,
            'created_at': self.created_at.isoformat()
        }