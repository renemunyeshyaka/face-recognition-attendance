from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
import os
from datetime import datetime, date, time, timedelta
import base64
import pickle
from models import db, Staff, Attendance, MealDeduction, Payment, RandomCheck
from face_recognition import FaceRecognitionSystem
from database import init_db
from config import Config
from shifts import shifts_bp
from geolocation import geolocation_bp
from offline_mode import offline_bp
from leave_management import leave_bp
from roles_permissions import roles_bp
from notifications import notifications_bp
from auth import auth_bp
from user_management import user_mgmt_bp
from email_service import init_mail

app = Flask(__name__)
app.url_map.strict_slashes = False  # Disable strict trailing slashes
app.config.from_object(Config)

# JWT Configuration
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)

# Email Configuration (Optional - for development, prints to console)
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', None)  # e.g., 'smtp.gmail.com'
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True') == 'True'
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', None)
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', None)
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@attendance.com')
app.config['FRONTEND_URL'] = os.environ.get('FRONTEND_URL', 'http://localhost:3000')

CORS(app)

# Initialize extensions
jwt = JWTManager(app)
init_mail(app)

# Initialize database and face recognition
init_db(app)
face_system = FaceRecognitionSystem()

# Register blueprints
app.register_blueprint(auth_bp)  # Authentication routes
app.register_blueprint(user_mgmt_bp)  # User management
app.register_blueprint(shifts_bp)
app.register_blueprint(geolocation_bp)
app.register_blueprint(offline_bp)
app.register_blueprint(leave_bp)
app.register_blueprint(roles_bp)
app.register_blueprint(notifications_bp)

# Ensure upload directories exist
os.makedirs(Config.IMAGE_UPLOAD_PATH, exist_ok=True)
os.makedirs(Config.FACE_ENCODINGS_PATH, exist_ok=True)

# Home route
@app.route('/')
def home():
    """API home endpoint"""
    return jsonify({
        'message': 'Face Recognition Attendance API',
        'version': '1.0',
        'endpoints': {
            'staff_register': '/api/staff/register',
            'check_in': '/api/attendance/check-in',
            'check_out': '/api/attendance/check-out',
            'take_meal': '/api/meal/take',
            'random_check': '/api/attendance/random-check',
            'calculate_payment': '/api/payments/calculate/<staff_id>',
            'daily_report': '/api/reports/daily',
            'list_staff': '/api/staff',
            'get_staff': '/api/staff/<staff_id>',
            'shifts': {
                'get_shifts': '/api/shifts/',
                'create_shift': 'POST /api/shifts/',
                'get_staff_current_shift': '/api/shifts/staff/<staff_id>/current',
                'assign_shift': 'POST /api/shifts/staff/<staff_id>/assign',
                'shift_history': '/api/shifts/staff/<staff_id>/history',
                'tardiness_report': '/api/shifts/report/tardiness?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD',
                'overtime_report': '/api/shifts/report/overtime?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD'
            },
            'geolocation': {
                'get_zones': '/api/geolocation/zones',
                'create_zone': 'POST /api/geolocation/zones',
                'verify_location': 'POST /api/geolocation/verify-location/<staff_id>',
                'record_check': 'POST /api/geolocation/check',
                'unauthorized_locations_report': '/api/geolocation/report/unauthorized-locations?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD',
                'zone_usage_report': '/api/geolocation/report/zone-usage?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD'
            }
        }
    })

# Staff Registration Endpoints
@app.route('/api/staff/register', methods=['POST'])
def register_staff():
    """Register new staff with face"""
    try:
        data = request.form
        file = request.files.get('photo')
        
        if not file:
            return jsonify({'error': 'Photo is required'}), 400
        
        # Save uploaded image
        filename = f"{datetime.now().timestamp()}_{file.filename}"
        filepath = os.path.join(Config.IMAGE_UPLOAD_PATH, filename)
        file.save(filepath)
        
        # Create staff record
        new_staff = Staff(
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data.get('email'),
            phone=data.get('phone'),
            identity_card=data['identity_card'],
            daily_salary=float(data['daily_salary']),
            payment_preference=data.get('payment_preference', 'daily')
        )
        
        db.session.add(new_staff)
        db.session.flush()  # Get the ID without committing
        
        # Register face
        encoding_str, message = face_system.register_face(filepath, new_staff.id)
        
        if encoding_str:
            new_staff.face_encoding = encoding_str
            new_staff.photo_path = filepath
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Staff registered successfully',
                'staff_id': new_staff.id,
                'face_message': message
            }), 201
        else:
            db.session.rollback()
            return jsonify({'error': f'Face registration failed: {message}'}), 400
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Attendance Endpoints
@app.route('/api/attendance/check-in', methods=['POST'])
def check_in():
    """Check-in with face verification"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        
        if not staff_id:
            return jsonify({'error': 'Staff ID is required'}), 400
        
        # Capture face
        success, result = face_system.capture_from_webcam('temp_capture.jpg')
        if not success:
            return jsonify({'error': result}), 400
        
        # Verify face
        is_verified, confidence_or_message = face_system.verify_presence(
            'temp_capture.jpg', 
            staff_id
        )
        
        if not is_verified:
            return jsonify({
                'error': 'Face verification failed',
                'details': confidence_or_message
            }), 401
        
        # Check if already checked in today
        today = date.today()
        existing = Attendance.query.filter_by(
            staff_id=staff_id, 
            date=today
        ).first()
        
        if existing and existing.check_in:
            return jsonify({'error': 'Already checked in today'}), 400
        
        if existing:
            existing.check_in = datetime.now()
        else:
            attendance = Attendance(
                staff_id=staff_id,
                date=today,
                check_in=datetime.now(),
                is_verified=True,
                verification_method='scheduled'
            )
            db.session.add(attendance)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Checked in successfully',
            'check_in_time': datetime.now().isoformat(),
            'confidence': confidence_or_message
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/attendance/check-out', methods=['POST'])
def check_out():
    """Check-out with face verification"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        
        if not staff_id:
            return jsonify({'error': 'Staff ID is required'}), 400
        
        # Capture face
        success, result = face_system.capture_from_webcam('temp_capture.jpg')
        if not success:
            return jsonify({'error': result}), 400
        
        # Verify face
        is_verified, confidence_or_message = face_system.verify_presence(
            'temp_capture.jpg', 
            staff_id
        )
        
        if not is_verified:
            return jsonify({
                'error': 'Face verification failed',
                'details': confidence_or_message
            }), 401
        
        # Get today's attendance
        today = date.today()
        attendance = Attendance.query.filter_by(
            staff_id=staff_id, 
            date=today
        ).first()
        
        if not attendance or not attendance.check_in:
            return jsonify({'error': 'No check-in found for today'}), 400
        
        if attendance.check_out:
            return jsonify({'error': 'Already checked out today'}), 400
        
        # Calculate work hours
        check_out_time = datetime.now()
        work_hours = (check_out_time - attendance.check_in).total_seconds() / 3600
        
        attendance.check_out = check_out_time
        attendance.work_hours = round(work_hours, 2)
        attendance.is_verified = True
        
        # Check if meal was taken
        meal = MealDeduction.query.filter_by(
            staff_id=staff_id,
            date=today
        ).first()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Checked out successfully',
            'check_out_time': check_out_time.isoformat(),
            'work_hours': work_hours,
            'confidence': confidence_or_message
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Meal Management
@app.route('/api/meal/take', methods=['POST'])
def take_meal():
    """Record meal deduction"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        
        # Verify staff is checked in
        today = date.today()
        attendance = Attendance.query.filter_by(
            staff_id=staff_id,
            date=today
        ).first()
        
        if not attendance or not attendance.check_in:
            return jsonify({'error': 'Staff must be checked in to take meal'}), 400
        
        # Check if already took meal today
        existing_meal = MealDeduction.query.filter_by(
            staff_id=staff_id,
            date=today
        ).first()
        
        if existing_meal:
            return jsonify({'error': 'Already took meal today'}), 400
        
        meal = MealDeduction(
            staff_id=staff_id,
            date=today,
            meal_taken=True,
            meal_cost=Config.MEAL_COST
        )
        db.session.add(meal)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Meal recorded successfully',
            'meal_cost': Config.MEAL_COST
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Random Check Endpoint
@app.route('/api/attendance/random-check', methods=['POST'])
def random_check():
    """Perform random presence verification"""
    try:
        data = request.json
        staff_id = data.get('staff_id')
        location = data.get('location', 'Unknown')
        verified_by = data.get('verified_by', 'system')
        
        if not staff_id:
            return jsonify({'error': 'Staff ID is required'}), 400
        
        # Capture face
        success, result = face_system.capture_from_webcam('temp_capture.jpg')
        if not success:
            return jsonify({'error': result}), 400
        
        # Verify face
        is_verified, confidence_or_message = face_system.verify_presence(
            'temp_capture.jpg', 
            staff_id
        )
        
        random_check = RandomCheck(
            staff_id=staff_id,
            check_time=datetime.now(),
            is_present=is_verified,
            location=location,
            verified_by=verified_by
        )
        db.session.add(random_check)
        db.session.commit()
        
        if is_verified:
            return jsonify({
                'success': True,
                'message': 'Random check passed',
                'confidence': confidence_or_message
            })
        else:
            return jsonify({
                'error': 'Random check failed',
                'details': confidence_or_message
            }), 401
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Payment Calculation
@app.route('/api/payments/calculate/<int:staff_id>', methods=['GET'])
def calculate_payment(staff_id):
    """Calculate payment for staff"""
    try:
        period_start = request.args.get('start', date.today().replace(day=1))
        period_end = request.args.get('end', date.today())
        
        if isinstance(period_start, str):
            period_start = datetime.strptime(period_start, '%Y-%m-%d').date()
        if isinstance(period_end, str):
            period_end = datetime.strptime(period_end, '%Y-%m-%d').date()
        
        # Get attendances in period
        attendances = Attendance.query.filter(
            Attendance.staff_id == staff_id,
            Attendance.date >= period_start,
            Attendance.date <= period_end,
            Attendance.check_in.isnot(None),
            Attendance.check_out.isnot(None)
        ).all()
        
        total_days = len(attendances)
        
        # Get staff info
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'error': 'Staff not found'}), 404
        
        total_salary = total_days * staff.daily_salary
        
        # Calculate meal deductions
        meals = MealDeduction.query.filter(
            MealDeduction.staff_id == staff_id,
            MealDeduction.date >= period_start,
            MealDeduction.date <= period_end,
            MealDeduction.meal_taken == True
        ).all()
        
        total_meal_deductions = sum(meal.meal_cost for meal in meals)
        net_amount = total_salary - total_meal_deductions
        
        return jsonify({
            'staff': staff.to_dict(),
            'period': {
                'start': period_start.isoformat(),
                'end': period_end.isoformat()
            },
            'calculation': {
                'total_days': total_days,
                'daily_salary': staff.daily_salary,
                'total_salary': total_salary,
                'total_meal_deductions': total_meal_deductions,
                'net_amount': net_amount
            },
            'attendances': [
                {
                    'date': att.date.isoformat(),
                    'check_in': att.check_in.isoformat() if att.check_in else None,
                    'check_out': att.check_out.isoformat() if att.check_out else None,
                    'work_hours': att.work_hours
                } for att in attendances
            ]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Reports and Dashboard
@app.route('/api/reports/daily', methods=['GET'])
def daily_report():
    """Get daily attendance report"""
    try:
        report_date = request.args.get('date', date.today())
        if isinstance(report_date, str):
            report_date = datetime.strptime(report_date, '%Y-%m-%d').date()
        
        attendances = Attendance.query.filter_by(date=report_date).all()
        
        present_staff = [att for att in attendances if att.check_in]
        absent_staff = Staff.query.filter(
            Staff.is_active == True,
            ~Staff.id.in_([att.staff_id for att in present_staff])
        ).all()
        
        return jsonify({
            'date': report_date.isoformat(),
            'summary': {
                'total_staff': len(present_staff) + len(absent_staff),
                'present': len(present_staff),
                'absent': len(absent_staff),
                'on_time': len([att for att in present_staff 
                              if att.check_in.time() <= Config.WORK_START_TIME]),
                'late': len([att for att in present_staff 
                            if att.check_in.time() > Config.WORK_START_TIME])
            },
            'present_staff': [
                {
                    'staff_id': att.staff_id,
                    'name': f"{att.staff.first_name} {att.staff.last_name}",
                    'check_in': att.check_in.isoformat() if att.check_in else None,
                    'check_out': att.check_out.isoformat() if att.check_out else None,
                    'work_hours': att.work_hours
                } for att in attendances if att.check_in
            ],
            'absent_staff': [
                {
                    'staff_id': staff.id,
                    'name': f"{staff.first_name} {staff.last_name}"
                } for staff in absent_staff
            ]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Staff Management
@app.route('/api/staff', methods=['GET'])
def get_all_staff():
    """Get all staff"""
    try:
        staff_list = Staff.query.filter_by(is_active=True).all()
        return jsonify([staff.to_dict() for staff in staff_list])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/staff/<int:staff_id>', methods=['GET'])
def get_staff(staff_id):
    """Get staff by ID"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'error': 'Staff not found'}), 404
        return jsonify(staff.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)