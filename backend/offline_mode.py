"""
Offline Mode API
Handles offline clock-in/out records and automatic synchronization
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date
from models import db, OfflineRecord, Attendance, AttendanceDetail, Staff, Shift, StaffShift
from functools import wraps

offline_bp = Blueprint('offline', __name__, url_prefix='/api/offline')

def require_auth(f):
    """Decorator for endpoint authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # TODO: Implement proper authentication
        return f(*args, **kwargs)
    return decorated_function

# ===== OFFLINE RECORDS MANAGEMENT =====

@offline_bp.route('/records', methods=['POST'])
@require_auth
def create_offline_record():
    """Create offline record when offline"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('staff_id') or not data.get('recorded_date'):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        staff = Staff.query.get(data['staff_id'])
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        # Parse datetime fields
        check_in = None
        check_out = None
        
        if data.get('check_in'):
            try:
                check_in = datetime.fromisoformat(data['check_in'])
            except:
                check_in = datetime.strptime(data['check_in'], '%Y-%m-%d %H:%M:%S')
        
        if data.get('check_out'):
            try:
                check_out = datetime.fromisoformat(data['check_out'])
            except:
                check_out = datetime.strptime(data['check_out'], '%Y-%m-%d %H:%M:%S')
        
        # Create offline record
        offline_record = OfflineRecord(
            staff_id=data['staff_id'],
            check_in=check_in,
            check_out=check_out,
            recorded_date=datetime.strptime(data['recorded_date'], '%Y-%m-%d').date(),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            sync_status='pending'
        )
        
        db.session.add(offline_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Offline record created successfully',
            'data': offline_record.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@offline_bp.route('/records', methods=['GET'])
@require_auth
def get_offline_records():
    """Get pending offline records"""
    try:
        status = request.args.get('status', 'pending')
        staff_id = request.args.get('staff_id')
        
        query = OfflineRecord.query
        
        if staff_id:
            query = query.filter_by(staff_id=staff_id)
        
        if status:
            query = query.filter_by(sync_status=status)
        
        records = query.order_by(OfflineRecord.submission_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [record.to_dict() for record in records]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@offline_bp.route('/records/<int:record_id>', methods=['GET'])
@require_auth
def get_offline_record(record_id):
    """Get specific offline record"""
    try:
        record = OfflineRecord.query.get(record_id)
        if not record:
            return jsonify({'success': False, 'error': 'Record not found'}), 404
        
        return jsonify({
            'success': True,
            'data': record.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@offline_bp.route('/records/<int:record_id>', methods=['DELETE'])
@require_auth
def delete_offline_record(record_id):
    """Delete offline record (before sync)"""
    try:
        record = OfflineRecord.query.get(record_id)
        if not record:
            return jsonify({'success': False, 'error': 'Record not found'}), 404
        
        if record.synced:
            return jsonify({'success': False, 'error': 'Cannot delete synced record'}), 400
        
        db.session.delete(record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Offline record deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== SYNCHRONIZATION =====

@offline_bp.route('/sync', methods=['POST'])
@require_auth
def sync_offline_records():
    """Synchronize pending offline records to main database"""
    try:
        data = request.get_json()
        staff_id = data.get('staff_id')
        record_ids = data.get('record_ids', [])  # Specific records to sync, or all if empty
        
        # Get records to sync
        query = OfflineRecord.query.filter_by(sync_status='pending')
        
        if staff_id:
            query = query.filter_by(staff_id=staff_id)
        
        if record_ids:
            query = query.filter(OfflineRecord.id.in_(record_ids))
        
        records = query.all()
        
        if not records:
            return jsonify({
                'success': True,
                'message': 'No pending records to sync',
                'synced_count': 0
            }), 200
        
        synced_count = 0
        failed_count = 0
        conflicts = []
        
        for offline_record in records:
            try:
                # Check for conflict - existing attendance record for same staff on same date
                existing = Attendance.query.filter_by(
                    staff_id=offline_record.staff_id,
                    date=offline_record.recorded_date
                ).first()
                
                if existing:
                    # Conflict: attendance already exists
                    offline_record.sync_status = 'conflict'
                    offline_record.sync_note = 'Attendance record already exists for this date'
                    conflicts.append({
                        'record_id': offline_record.id,
                        'staff_id': offline_record.staff_id,
                        'date': str(offline_record.recorded_date),
                        'reason': 'Duplicate attendance record'
                    })
                else:
                    # Create main attendance record
                    attendance = Attendance(
                        staff_id=offline_record.staff_id,
                        date=offline_record.recorded_date,
                        check_in=offline_record.check_in,
                        check_out=offline_record.check_out,
                        is_verified=False,
                        verification_method='offline_sync'
                    )
                    
                    db.session.add(attendance)
                    db.session.flush()  # Get the ID without committing
                    
                    # Create attendance details if we have check times
                    if offline_record.check_in:
                        # Get staff's shift for that date
                        staff_shift = StaffShift.query.filter(
                            StaffShift.staff_id == offline_record.staff_id,
                            StaffShift.start_date <= offline_record.recorded_date,
                            (StaffShift.end_date.is_(None) | (StaffShift.end_date >= offline_record.recorded_date)),
                            StaffShift.is_active == True
                        ).first()
                        
                        if staff_shift:
                            shift = staff_shift.shift
                            
                            # Calculate tardiness
                            check_in_time = offline_record.check_in.time()
                            tardiness = 0
                            if check_in_time > shift.start_time:
                                delta = datetime.combine(date.today(), check_in_time) - \
                                       datetime.combine(date.today(), shift.start_time)
                                tardiness = max(0, int(delta.total_seconds() / 60))
                            
                            # Calculate early departure
                            early_departure = 0
                            if offline_record.check_out:
                                check_out_time = offline_record.check_out.time()
                                if check_out_time < shift.end_time:
                                    delta = datetime.combine(date.today(), shift.end_time) - \
                                           datetime.combine(date.today(), check_out_time)
                                    early_departure = max(0, int(delta.total_seconds() / 60))
                            
                            # Calculate work hours and overtime
                            actual_work_hours = 0
                            overtime_hours = 0
                            if offline_record.check_in and offline_record.check_out:
                                delta = offline_record.check_out - offline_record.check_in
                                actual_work_hours = delta.total_seconds() / 3600
                                
                                expected_hours = (datetime.combine(date.today(), shift.end_time) - 
                                                datetime.combine(date.today(), shift.start_time)).total_seconds() / 3600
                                
                                if actual_work_hours > expected_hours:
                                    overtime_hours = actual_work_hours - expected_hours
                            
                            # Determine status
                            status = 'present'
                            if tardiness > 0 and early_departure == 0:
                                status = 'late'
                            elif early_departure > 0 and tardiness == 0:
                                status = 'early_departure'
                            elif tardiness > 0 and early_departure > 0:
                                status = 'partial'
                            
                            detail = AttendanceDetail(
                                attendance_id=attendance.id,
                                shift_id=shift.id,
                                check_in_time=offline_record.check_in,
                                check_out_time=offline_record.check_out,
                                scheduled_start=shift.start_time,
                                scheduled_end=shift.end_time,
                                tardiness_minutes=tardiness,
                                early_departure_minutes=early_departure,
                                status=status,
                                actual_work_hours=actual_work_hours,
                                overtime_hours=overtime_hours,
                                is_verified=True
                            )
                            
                            db.session.add(detail)
                    
                    # Mark as synced
                    offline_record.synced = True
                    offline_record.synced_date = datetime.utcnow()
                    offline_record.sync_status = 'synced'
                    
                    synced_count += 1
            
            except Exception as e:
                offline_record.sync_status = 'failed'
                offline_record.sync_note = str(e)
                failed_count += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Synchronization completed',
            'synced_count': synced_count,
            'failed_count': failed_count,
            'conflict_count': len(conflicts),
            'conflicts': conflicts
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@offline_bp.route('/sync/status', methods=['GET'])
@require_auth
def sync_status():
    """Get synchronization status"""
    try:
        pending = OfflineRecord.query.filter_by(sync_status='pending').count()
        synced = OfflineRecord.query.filter_by(sync_status='synced').count()
        conflicts = OfflineRecord.query.filter_by(sync_status='conflict').count()
        failed = OfflineRecord.query.filter_by(sync_status='failed').count()
        
        return jsonify({
            'success': True,
            'data': {
                'pending': pending,
                'synced': synced,
                'conflicts': conflicts,
                'failed': failed,
                'total': pending + synced + conflicts + failed
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@offline_bp.route('/sync/report', methods=['GET'])
@require_auth
def sync_report():
    """Get detailed sync report"""
    try:
        staff_id = request.args.get('staff_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        query = OfflineRecord.query
        
        if staff_id:
            query = query.filter_by(staff_id=staff_id)
        
        if start_date:
            query = query.filter(OfflineRecord.recorded_date >= start_date)
        
        if end_date:
            query = query.filter(OfflineRecord.recorded_date <= end_date)
        
        records = query.order_by(OfflineRecord.recorded_date.desc()).all()
        
        # Group by status
        report = {
            'total': len(records),
            'by_status': {
                'pending': [],
                'synced': [],
                'conflict': [],
                'failed': []
            },
            'by_staff': {}
        }
        
        for record in records:
            # By status
            report['by_status'][record.sync_status].append(record.to_dict())
            
            # By staff
            if record.staff_id not in report['by_staff']:
                staff = Staff.query.get(record.staff_id)
                report['by_staff'][record.staff_id] = {
                    'staff_name': f"{staff.first_name} {staff.last_name}",
                    'records': []
                }
            
            report['by_staff'][record.staff_id]['records'].append(record.to_dict())
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
