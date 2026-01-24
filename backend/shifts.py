"""
Shift and Schedule Management API
Handles shift creation, staff assignment, and schedule management
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date, time, timedelta
from models import db, Shift, StaffShift, Attendance, AttendanceDetail, Staff
from functools import wraps

shifts_bp = Blueprint('shifts', __name__, url_prefix='/api/shifts')

def require_auth(f):
    """Decorator for endpoint authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # TODO: Implement proper authentication
        return f(*args, **kwargs)
    return decorated_function

# ===== SHIFT MANAGEMENT =====

@shifts_bp.route('/', methods=['GET'])
@require_auth
def get_shifts():
    """Get all shifts"""
    try:
        shifts = Shift.query.filter_by(is_active=True).all()
        return jsonify({
            'success': True,
            'data': [shift.to_dict() for shift in shifts]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/', methods=['POST'])
@require_auth
def create_shift():
    """Create a new shift"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('start_time') or not data.get('end_time'):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Parse time strings
        start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        
        # Check if shift already exists
        existing = Shift.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({'success': False, 'error': 'Shift already exists'}), 400
        
        shift = Shift(
            name=data['name'],
            start_time=start_time,
            end_time=end_time,
            shift_type=data.get('shift_type', 'regular'),
            description=data.get('description')
        )
        
        db.session.add(shift)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Shift created successfully',
            'data': shift.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/<int:shift_id>', methods=['GET'])
@require_auth
def get_shift(shift_id):
    """Get specific shift"""
    try:
        shift = Shift.query.get(shift_id)
        if not shift:
            return jsonify({'success': False, 'error': 'Shift not found'}), 404
        
        return jsonify({
            'success': True,
            'data': shift.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/<int:shift_id>', methods=['PUT'])
@require_auth
def update_shift(shift_id):
    """Update a shift"""
    try:
        shift = Shift.query.get(shift_id)
        if not shift:
            return jsonify({'success': False, 'error': 'Shift not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            shift.name = data['name']
        if 'start_time' in data:
            shift.start_time = datetime.strptime(data['start_time'], '%H:%M').time()
        if 'end_time' in data:
            shift.end_time = datetime.strptime(data['end_time'], '%H:%M').time()
        if 'shift_type' in data:
            shift.shift_type = data['shift_type']
        if 'description' in data:
            shift.description = data['description']
        if 'is_active' in data:
            shift.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Shift updated successfully',
            'data': shift.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== STAFF SHIFT ASSIGNMENT =====

@shifts_bp.route('/staff/<int:staff_id>/current', methods=['GET'])
@require_auth
def get_staff_current_shift(staff_id):
    """Get current shift for a staff member"""
    try:
        today = date.today()
        staff_shift = StaffShift.query.filter(
            StaffShift.staff_id == staff_id,
            StaffShift.start_date <= today,
            (StaffShift.end_date.is_(None) | (StaffShift.end_date >= today)),
            StaffShift.is_active == True
        ).first()
        
        if not staff_shift:
            return jsonify({'success': False, 'error': 'No active shift found'}), 404
        
        return jsonify({
            'success': True,
            'data': staff_shift.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/staff/<int:staff_id>/assign', methods=['POST'])
@require_auth
def assign_shift_to_staff(staff_id):
    """Assign a shift to a staff member"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        data = request.get_json()
        
        if not data.get('shift_id') or not data.get('start_date'):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        shift = Shift.query.get(data['shift_id'])
        if not shift:
            return jsonify({'success': False, 'error': 'Shift not found'}), 404
        
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date() if data.get('end_date') else None
        
        staff_shift = StaffShift(
            staff_id=staff_id,
            shift_id=data['shift_id'],
            start_date=start_date,
            end_date=end_date
        )
        
        db.session.add(staff_shift)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Shift assigned successfully',
            'data': staff_shift.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/staff/<int:staff_id>/history', methods=['GET'])
@require_auth
def get_staff_shift_history(staff_id):
    """Get shift history for a staff member"""
    try:
        staff_shifts = StaffShift.query.filter_by(staff_id=staff_id).order_by(
            StaffShift.start_date.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [shift.to_dict() for shift in staff_shifts]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== ATTENDANCE DETAIL & TARDINESS TRACKING =====

def calculate_tardiness(check_in_time, scheduled_start):
    """Calculate tardiness in minutes"""
    check_in_hour = check_in_time.time()
    delta = datetime.combine(date.today(), check_in_hour) - datetime.combine(date.today(), scheduled_start)
    return max(0, int(delta.total_seconds() / 60))

def calculate_early_departure(check_out_time, scheduled_end):
    """Calculate early departure in minutes"""
    check_out_hour = check_out_time.time()
    delta = datetime.combine(date.today(), scheduled_end) - datetime.combine(date.today(), check_out_hour)
    return max(0, int(delta.total_seconds() / 60))

def determine_attendance_status(tardiness, early_departure, is_absent):
    """Determine attendance status based on conditions"""
    if is_absent:
        return 'absent'
    if tardiness > 0 and early_departure == 0:
        return 'late'
    if early_departure > 0 and tardiness == 0:
        return 'early_departure'
    if tardiness > 0 and early_departure > 0:
        return 'partial'
    return 'present'

@shifts_bp.route('/attendance/<int:attendance_id>/details', methods=['POST'])
@require_auth
def record_attendance_details(attendance_id):
    """Record detailed attendance information with tardiness tracking"""
    try:
        attendance = Attendance.query.get(attendance_id)
        if not attendance:
            return jsonify({'success': False, 'error': 'Attendance record not found'}), 404
        
        data = request.get_json()
        
        # Get staff's current shift
        staff_shift = StaffShift.query.filter(
            StaffShift.staff_id == attendance.staff_id,
            StaffShift.start_date <= attendance.date,
            (StaffShift.end_date.is_(None) | (StaffShift.end_date >= attendance.date)),
            StaffShift.is_active == True
        ).first()
        
        if not staff_shift:
            return jsonify({'success': False, 'error': 'No active shift found for staff'}), 400
        
        shift = staff_shift.shift
        tardiness = 0
        early_departure = 0
        
        # Calculate tardiness if check_in exists
        if attendance.check_in:
            tardiness = calculate_tardiness(attendance.check_in, shift.start_time)
        
        # Calculate early departure if check_out exists
        if attendance.check_out:
            early_departure = calculate_early_departure(attendance.check_out, shift.end_time)
        
        is_absent = data.get('absence', False)
        status = determine_attendance_status(tardiness, early_departure, is_absent)
        
        # Calculate actual work hours
        actual_work_hours = 0
        overtime_hours = 0
        if attendance.check_in and attendance.check_out:
            delta = attendance.check_out - attendance.check_in
            actual_work_hours = delta.total_seconds() / 3600
            
            # Calculate expected hours
            expected_hours = (datetime.combine(date.today(), shift.end_time) - 
                            datetime.combine(date.today(), shift.start_time)).total_seconds() / 3600
            
            if actual_work_hours > expected_hours:
                overtime_hours = actual_work_hours - expected_hours
        
        # Create or update attendance details
        detail = AttendanceDetail.query.filter_by(attendance_id=attendance_id).first()
        if detail:
            detail.shift_id = shift.id
            detail.check_in_time = attendance.check_in
            detail.check_out_time = attendance.check_out
            detail.scheduled_start = shift.start_time
            detail.scheduled_end = shift.end_time
            detail.tardiness_minutes = tardiness
            detail.early_departure_minutes = early_departure
            detail.absence = is_absent
            detail.status = status
            detail.actual_work_hours = actual_work_hours
            detail.overtime_hours = overtime_hours
            detail.is_verified = True
        else:
            detail = AttendanceDetail(
                attendance_id=attendance_id,
                shift_id=shift.id,
                check_in_time=attendance.check_in,
                check_out_time=attendance.check_out,
                scheduled_start=shift.start_time,
                scheduled_end=shift.end_time,
                tardiness_minutes=tardiness,
                early_departure_minutes=early_departure,
                absence=is_absent,
                status=status,
                actual_work_hours=actual_work_hours,
                overtime_hours=overtime_hours,
                is_verified=True
            )
            db.session.add(detail)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Attendance details recorded successfully',
            'data': detail.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/report/tardiness', methods=['GET'])
@require_auth
def get_tardiness_report():
    """Get tardiness report for all staff"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'success': False, 'error': 'start_date and end_date required'}), 400
        
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        details = AttendanceDetail.query.filter(
            AttendanceDetail.tardiness_minutes > 0,
            Attendance.date.between(start, end)
        ).join(Attendance).all()
        
        report = []
        for detail in details:
            staff = detail.attendance.staff
            report.append({
                'staff_id': staff.id,
                'staff_name': f"{staff.first_name} {staff.last_name}",
                'date': str(detail.attendance.date),
                'tardiness_minutes': detail.tardiness_minutes,
                'status': detail.status
            })
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@shifts_bp.route('/report/overtime', methods=['GET'])
@require_auth
def get_overtime_report():
    """Get overtime report for all staff"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'success': False, 'error': 'start_date and end_date required'}), 400
        
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        details = AttendanceDetail.query.filter(
            AttendanceDetail.overtime_hours > 0,
            Attendance.date.between(start, end)
        ).join(Attendance).all()
        
        report = []
        for detail in details:
            staff = detail.attendance.staff
            report.append({
                'staff_id': staff.id,
                'staff_name': f"{staff.first_name} {staff.last_name}",
                'date': str(detail.attendance.date),
                'overtime_hours': round(detail.overtime_hours, 2),
                'shift': detail.shift.name if detail.shift else 'N/A'
            })
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
