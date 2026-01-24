"""
Notifications and Alerts API
Handles SMS, Email, and In-app notifications
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, time
from models import db, Notification, NotificationPreference, Staff, Attendance, AttendanceDetail, Leave, RandomCheck
from functools import wraps
import json

notifications_bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')

def require_auth(f):
    """Decorator for endpoint authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # TODO: Implement proper authentication
        return f(*args, **kwargs)
    return decorated_function

def is_quiet_hours(staff_id):
    """Check if current time is in quiet hours"""
    pref = NotificationPreference.query.filter_by(staff_id=staff_id).first()
    if not pref or not pref.quiet_hours_start or not pref.quiet_hours_end:
        return False
    
    current_time = datetime.now().time()
    
    # Handle cases where end_time is before start_time (e.g., 22:00 to 08:00)
    if pref.quiet_hours_end > pref.quiet_hours_start:
        return pref.quiet_hours_start <= current_time <= pref.quiet_hours_end
    else:
        return current_time >= pref.quiet_hours_start or current_time <= pref.quiet_hours_end

def get_notification_channels(staff_id, notification_type):
    """Get enabled notification channels for staff"""
    pref = NotificationPreference.query.filter_by(staff_id=staff_id).first()
    
    if not pref:
        # Create default preference
        pref = NotificationPreference(
            staff_id=staff_id,
            preferred_channels={'in_app': True, 'email': False, 'sms': False}
        )
        db.session.add(pref)
        db.session.commit()
    
    # Check if notification type is enabled
    if notification_type == 'tardiness' and not pref.enable_tardiness_notification:
        return {}
    elif notification_type == 'absence' and not pref.enable_absence_notification:
        return {}
    elif notification_type == 'random_check' and not pref.enable_random_check_notification:
        return {}
    elif notification_type == 'leave_approval' and not pref.enable_leave_approval_notification:
        return {}
    
    # Don't send if in quiet hours
    if is_quiet_hours(staff_id):
        return {'in_app': True}  # Still show in-app
    
    return pref.preferred_channels

# ===== NOTIFICATION PREFERENCE MANAGEMENT =====

@notifications_bp.route('/preferences/<int:staff_id>', methods=['GET'])
@require_auth
def get_notification_preference(staff_id):
    """Get notification preferences for staff"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        pref = NotificationPreference.query.filter_by(staff_id=staff_id).first()
        
        if not pref:
            # Create default
            pref = NotificationPreference(
                staff_id=staff_id,
                email=staff.email,
                phone=staff.phone
            )
            db.session.add(pref)
            db.session.commit()
        
        return jsonify({
            'success': True,
            'data': pref.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/preferences/<int:staff_id>', methods=['PUT'])
@require_auth
def update_notification_preference(staff_id):
    """Update notification preferences for staff"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        data = request.get_json()
        
        pref = NotificationPreference.query.filter_by(staff_id=staff_id).first()
        
        if not pref:
            pref = NotificationPreference(staff_id=staff_id)
        
        # Update fields
        if 'email' in data:
            pref.email = data['email']
        
        if 'phone' in data:
            pref.phone = data['phone']
        
        if 'enable_tardiness_notification' in data:
            pref.enable_tardiness_notification = data['enable_tardiness_notification']
        
        if 'enable_absence_notification' in data:
            pref.enable_absence_notification = data['enable_absence_notification']
        
        if 'enable_random_check_notification' in data:
            pref.enable_random_check_notification = data['enable_random_check_notification']
        
        if 'enable_leave_approval_notification' in data:
            pref.enable_leave_approval_notification = data['enable_leave_approval_notification']
        
        if 'preferred_channels' in data:
            pref.preferred_channels = data['preferred_channels']
        
        if 'quiet_hours_start' in data and data['quiet_hours_start']:
            pref.quiet_hours_start = datetime.strptime(data['quiet_hours_start'], '%H:%M').time()
        
        if 'quiet_hours_end' in data and data['quiet_hours_end']:
            pref.quiet_hours_end = datetime.strptime(data['quiet_hours_end'], '%H:%M').time()
        
        db.session.add(pref)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Preferences updated successfully',
            'data': pref.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== NOTIFICATION CREATION & MANAGEMENT =====

@notifications_bp.route('/send', methods=['POST'])
@require_auth
def send_notification():
    """Send a notification to staff"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['staff_id', 'notification_type', 'title', 'message']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        staff = Staff.query.get(data['staff_id'])
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        # Get enabled channels
        channels = get_notification_channels(data['staff_id'], data['notification_type'])
        
        # Create notification
        notification = Notification(
            staff_id=data['staff_id'],
            notification_type=data['notification_type'],
            title=data['title'],
            message=data['message'],
            related_record_type=data.get('related_record_type'),
            related_record_id=data.get('related_record_id'),
            channels=channels,
            is_read=False
        )
        
        db.session.add(notification)
        db.session.commit()
        
        # TODO: Implement actual SMS/Email sending
        # For now, just log the notification
        
        return jsonify({
            'success': True,
            'message': 'Notification sent successfully',
            'channels': channels,
            'data': notification.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/<int:staff_id>', methods=['GET'])
@require_auth
def get_notifications(staff_id):
    """Get notifications for staff"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        notification_type = request.args.get('notification_type')
        limit = int(request.args.get('limit', 50))
        
        query = Notification.query.filter_by(staff_id=staff_id)
        
        if unread_only:
            query = query.filter_by(is_read=False)
        
        if notification_type:
            query = query.filter_by(notification_type=notification_type)
        
        notifications = query.order_by(Notification.created_at.desc()).limit(limit).all()
        
        return jsonify({
            'success': True,
            'data': [notif.to_dict() for notif in notifications]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/<int:notif_id>/read', methods=['PUT'])
@require_auth
def mark_as_read(notif_id):
    """Mark notification as read"""
    try:
        notif = Notification.query.get(notif_id)
        if not notif:
            return jsonify({'success': False, 'error': 'Notification not found'}), 404
        
        notif.is_read = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Notification marked as read',
            'data': notif.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/<int:staff_id>/mark-all-read', methods=['PUT'])
@require_auth
def mark_all_as_read(staff_id):
    """Mark all notifications as read for staff"""
    try:
        notifications = Notification.query.filter_by(
            staff_id=staff_id,
            is_read=False
        ).all()
        
        count = len(notifications)
        
        for notif in notifications:
            notif.is_read = True
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Marked {count} notifications as read'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/<int:notif_id>', methods=['DELETE'])
@require_auth
def delete_notification(notif_id):
    """Delete a notification"""
    try:
        notif = Notification.query.get(notif_id)
        if not notif:
            return jsonify({'success': False, 'error': 'Notification not found'}), 404
        
        db.session.delete(notif)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Notification deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== AUTOMATIC ALERTS =====

@notifications_bp.route('/alerts/tardiness', methods=['POST'])
@require_auth
def send_tardiness_alert():
    """Send tardiness alert"""
    try:
        data = request.get_json()
        staff_id = data.get('staff_id')
        tardiness_minutes = data.get('tardiness_minutes')
        
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        title = f"Tardiness Alert"
        message = f"You were {tardiness_minutes} minutes late today"
        
        channels = get_notification_channels(staff_id, 'tardiness')
        
        notification = Notification(
            staff_id=staff_id,
            notification_type='tardiness',
            title=title,
            message=message,
            channels=channels
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Tardiness alert sent',
            'data': notification.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/alerts/absence', methods=['POST'])
@require_auth
def send_absence_alert():
    """Send absence alert"""
    try:
        data = request.get_json()
        staff_id = data.get('staff_id')
        
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        title = "Unjustified Absence Alert"
        message = "You have an unjustified absence today"
        
        channels = get_notification_channels(staff_id, 'absence')
        
        notification = Notification(
            staff_id=staff_id,
            notification_type='absence',
            title=title,
            message=message,
            channels=channels
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Absence alert sent',
            'data': notification.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/alerts/random-check', methods=['POST'])
@require_auth
def send_random_check_alert():
    """Send random check alert"""
    try:
        data = request.get_json()
        staff_id = data.get('staff_id')
        
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        title = "Random Check Alert"
        message = "You have been selected for a random presence check"
        
        channels = get_notification_channels(staff_id, 'random_check')
        
        notification = Notification(
            staff_id=staff_id,
            notification_type='random_check',
            title=title,
            message=message,
            channels=channels
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Random check alert sent',
            'data': notification.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@notifications_bp.route('/alerts/leave-approval', methods=['POST'])
@require_auth
def send_leave_approval_alert():
    """Send leave approval alert"""
    try:
        data = request.get_json()
        staff_id = data.get('staff_id')
        status = data.get('status')  # 'approved' or 'rejected'
        leave_type = data.get('leave_type')
        
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        title = f"Leave Request {status.capitalize()}"
        message = f"Your {leave_type} leave request has been {status}"
        
        channels = get_notification_channels(staff_id, 'leave_approval')
        
        notification = Notification(
            staff_id=staff_id,
            notification_type='leave_approval',
            title=title,
            message=message,
            channels=channels
        )
        
        db.session.add(notification)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Leave approval alert sent',
            'data': notification.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== REPORTS =====

@notifications_bp.route('/report/summary', methods=['GET'])
@require_auth
def notification_summary():
    """Get notification summary"""
    try:
        staff_id = request.args.get('staff_id')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        query = Notification.query
        
        if staff_id:
            query = query.filter_by(staff_id=staff_id)
        
        if start_date:
            query = query.filter(Notification.created_at >= start_date)
        
        if end_date:
            query = query.filter(Notification.created_at <= end_date)
        
        notifications = query.all()
        
        summary = {
            'total': len(notifications),
            'unread': len([n for n in notifications if not n.is_read]),
            'by_type': {},
            'by_channel': {'in_app': 0, 'email': 0, 'sms': 0}
        }
        
        for notif in notifications:
            # By type
            if notif.notification_type not in summary['by_type']:
                summary['by_type'][notif.notification_type] = 0
            summary['by_type'][notif.notification_type] += 1
            
            # By channel
            if notif.channels:
                for channel, enabled in notif.channels.items():
                    if enabled:
                        summary['by_channel'][channel] += 1
        
        return jsonify({
            'success': True,
            'data': summary
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
