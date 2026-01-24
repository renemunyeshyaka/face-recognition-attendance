"""
Leave and Permissions Management API
Handles leave requests, special permissions, and approvals
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date
from models import db, Leave, SpecialPermission, Staff
from functools import wraps

leave_bp = Blueprint('leave', __name__, url_prefix='/api/leave')

def require_auth(f):
    """Decorator for endpoint authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # TODO: Implement proper authentication
        return f(*args, **kwargs)
    return decorated_function

# ===== LEAVE MANAGEMENT =====

@leave_bp.route('/request', methods=['POST'])
@require_auth
def request_leave():
    """Request a leave"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['staff_id', 'leave_type', 'start_date', 'end_date']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        staff = Staff.query.get(data['staff_id'])
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        # Validate dates
        try:
            start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        except:
            return jsonify({'success': False, 'error': 'Invalid date format (use YYYY-MM-DD)'}), 400
        
        if start_date > end_date:
            return jsonify({'success': False, 'error': 'Start date must be before end date'}), 400
        
        # Create leave request
        leave = Leave(
            staff_id=data['staff_id'],
            leave_type=data['leave_type'],
            reason=data.get('reason'),
            start_date=start_date,
            end_date=end_date,
            status='pending'
        )
        
        db.session.add(leave)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Leave request submitted successfully',
            'data': leave.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/requests', methods=['GET'])
@require_auth
def get_leave_requests():
    """Get leave requests with optional filters"""
    try:
        staff_id = request.args.get('staff_id')
        status = request.args.get('status')  # pending, approved, rejected, cancelled
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        query = Leave.query
        
        if staff_id:
            query = query.filter_by(staff_id=staff_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if start_date:
            query = query.filter(Leave.start_date >= start_date)
        
        if end_date:
            query = query.filter(Leave.end_date <= end_date)
        
        leaves = query.order_by(Leave.requested_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [leave.to_dict() for leave in leaves]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/requests/<int:leave_id>', methods=['GET'])
@require_auth
def get_leave_request(leave_id):
    """Get specific leave request"""
    try:
        leave = Leave.query.get(leave_id)
        if not leave:
            return jsonify({'success': False, 'error': 'Leave request not found'}), 404
        
        return jsonify({
            'success': True,
            'data': leave.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/requests/<int:leave_id>/approve', methods=['POST'])
@require_auth
def approve_leave(leave_id):
    """Approve a leave request"""
    try:
        leave = Leave.query.get(leave_id)
        if not leave:
            return jsonify({'success': False, 'error': 'Leave request not found'}), 404
        
        data = request.get_json()
        
        if leave.status != 'pending':
            return jsonify({'success': False, 'error': 'Cannot approve non-pending request'}), 400
        
        leave.status = 'approved'
        leave.approved_by = data.get('approved_by')
        leave.approval_date = datetime.utcnow()
        leave.approval_note = data.get('approval_note')
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Leave request approved successfully',
            'data': leave.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/requests/<int:leave_id>/reject', methods=['POST'])
@require_auth
def reject_leave(leave_id):
    """Reject a leave request"""
    try:
        leave = Leave.query.get(leave_id)
        if not leave:
            return jsonify({'success': False, 'error': 'Leave request not found'}), 404
        
        data = request.get_json()
        
        if leave.status != 'pending':
            return jsonify({'success': False, 'error': 'Cannot reject non-pending request'}), 400
        
        leave.status = 'rejected'
        leave.approved_by = data.get('approved_by')
        leave.approval_date = datetime.utcnow()
        leave.approval_note = data.get('approval_note', 'Request rejected')
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Leave request rejected successfully',
            'data': leave.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/requests/<int:leave_id>/cancel', methods=['POST'])
@require_auth
def cancel_leave(leave_id):
    """Cancel an approved leave"""
    try:
        leave = Leave.query.get(leave_id)
        if not leave:
            return jsonify({'success': False, 'error': 'Leave request not found'}), 404
        
        if leave.status != 'approved':
            return jsonify({'success': False, 'error': 'Only approved leaves can be cancelled'}), 400
        
        # Check if cancel date is before leave start date
        if date.today() >= leave.start_date:
            return jsonify({'success': False, 'error': 'Cannot cancel ongoing or past leave'}), 400
        
        leave.status = 'cancelled'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Leave request cancelled successfully',
            'data': leave.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== SPECIAL PERMISSIONS =====

@leave_bp.route('/permissions/request', methods=['POST'])
@require_auth
def request_special_permission():
    """Request a special permission"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['staff_id', 'permission_type', 'date']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        staff = Staff.query.get(data['staff_id'])
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        # Validate date
        try:
            perm_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        except:
            return jsonify({'success': False, 'error': 'Invalid date format (use YYYY-MM-DD)'}), 400
        
        # Parse times if provided
        start_time = None
        end_time = None
        
        if data.get('start_time'):
            try:
                start_time = datetime.strptime(data['start_time'], '%H:%M').time()
            except:
                pass
        
        if data.get('end_time'):
            try:
                end_time = datetime.strptime(data['end_time'], '%H:%M').time()
            except:
                pass
        
        # Create permission request
        permission = SpecialPermission(
            staff_id=data['staff_id'],
            permission_type=data['permission_type'],
            reason=data.get('reason'),
            date=perm_date,
            start_time=start_time,
            end_time=end_time,
            status='pending'
        )
        
        db.session.add(permission)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Permission request submitted successfully',
            'data': permission.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/permissions', methods=['GET'])
@require_auth
def get_special_permissions():
    """Get special permissions with optional filters"""
    try:
        staff_id = request.args.get('staff_id')
        status = request.args.get('status')  # pending, approved, rejected
        date_str = request.args.get('date')
        
        query = SpecialPermission.query
        
        if staff_id:
            query = query.filter_by(staff_id=staff_id)
        
        if status:
            query = query.filter_by(status=status)
        
        if date_str:
            query = query.filter_by(date=date_str)
        
        permissions = query.order_by(SpecialPermission.requested_date.desc()).all()
        
        return jsonify({
            'success': True,
            'data': [perm.to_dict() for perm in permissions]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/permissions/<int:perm_id>/approve', methods=['POST'])
@require_auth
def approve_permission(perm_id):
    """Approve a special permission"""
    try:
        permission = SpecialPermission.query.get(perm_id)
        if not permission:
            return jsonify({'success': False, 'error': 'Permission not found'}), 404
        
        data = request.get_json()
        
        if permission.status != 'pending':
            return jsonify({'success': False, 'error': 'Cannot approve non-pending request'}), 400
        
        permission.status = 'approved'
        permission.approved_by = data.get('approved_by')
        permission.approval_date = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Permission approved successfully',
            'data': permission.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/permissions/<int:perm_id>/reject', methods=['POST'])
@require_auth
def reject_permission(perm_id):
    """Reject a special permission"""
    try:
        permission = SpecialPermission.query.get(perm_id)
        if not permission:
            return jsonify({'success': False, 'error': 'Permission not found'}), 404
        
        data = request.get_json()
        
        if permission.status != 'pending':
            return jsonify({'success': False, 'error': 'Cannot reject non-pending request'}), 400
        
        permission.status = 'rejected'
        permission.approved_by = data.get('approved_by')
        permission.approval_date = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Permission rejected successfully',
            'data': permission.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== REPORTS =====

@leave_bp.route('/report/leaves', methods=['GET'])
@require_auth
def leave_report():
    """Generate leave report for date range"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        leave_type = request.args.get('leave_type')
        
        query = Leave.query.filter(Leave.status.in_(['approved', 'pending']))
        
        if start_date:
            query = query.filter(Leave.start_date >= start_date)
        
        if end_date:
            query = query.filter(Leave.end_date <= end_date)
        
        if leave_type:
            query = query.filter_by(leave_type=leave_type)
        
        leaves = query.order_by(Leave.start_date).all()
        
        report = {
            'total': len(leaves),
            'by_type': {},
            'by_staff': {}
        }
        
        for leave in leaves:
            # By type
            if leave.leave_type not in report['by_type']:
                report['by_type'][leave.leave_type] = 0
            report['by_type'][leave.leave_type] += 1
            
            # By staff
            if leave.staff_id not in report['by_staff']:
                staff = leave.staff
                report['by_staff'][leave.staff_id] = {
                    'staff_name': f"{staff.first_name} {staff.last_name}",
                    'leaves': []
                }
            
            report['by_staff'][leave.staff_id]['leaves'].append(leave.to_dict())
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@leave_bp.route('/report/pending-approvals', methods=['GET'])
@require_auth
def pending_approvals_report():
    """Get pending leave and permission approvals"""
    try:
        pending_leaves = Leave.query.filter_by(status='pending').all()
        pending_permissions = SpecialPermission.query.filter_by(status='pending').all()
        
        return jsonify({
            'success': True,
            'data': {
                'pending_leaves': [leave.to_dict() for leave in pending_leaves],
                'pending_permissions': [perm.to_dict() for perm in pending_permissions],
                'total_pending': len(pending_leaves) + len(pending_permissions)
            }
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
