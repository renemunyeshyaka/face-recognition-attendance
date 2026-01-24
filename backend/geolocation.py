"""
Geolocation and Zone Management API
Handles work zone creation, authorization, and location verification
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, date
from math import radians, sin, cos, sqrt, atan2
from models import db, GeolocationZone, AuthorizedZone, GeolocationCheck, Attendance, Staff, AttendanceDetail
from functools import wraps

geolocation_bp = Blueprint('geolocation', __name__, url_prefix='/api/geolocation')

def require_auth(f):
    """Decorator for endpoint authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # TODO: Implement proper authentication
        return f(*args, **kwargs)
    return decorated_function

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two coordinates in meters
    Using Haversine formula
    """
    R = 6371000  # Earth radius in meters
    
    lat1_rad = radians(float(lat1))
    lon1_rad = radians(float(lon1))
    lat2_rad = radians(float(lat2))
    lon2_rad = radians(float(lon2))
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = sin(dlat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    
    distance = R * c
    return distance

# ===== ZONE MANAGEMENT =====

@geolocation_bp.route('/zones', methods=['GET'])
@require_auth
def get_zones():
    """Get all active geolocation zones"""
    try:
        zones = GeolocationZone.query.filter_by(is_active=True).all()
        return jsonify({
            'success': True,
            'data': [zone.to_dict() for zone in zones]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/zones', methods=['POST'])
@require_auth
def create_zone():
    """Create a new work zone"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['name', 'latitude', 'longitude', 'radius_meters']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        # Check if zone already exists
        existing = GeolocationZone.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({'success': False, 'error': 'Zone already exists'}), 400
        
        zone = GeolocationZone(
            name=data['name'],
            description=data.get('description'),
            latitude=data['latitude'],
            longitude=data['longitude'],
            radius_meters=int(data['radius_meters'])
        )
        
        db.session.add(zone)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Zone created successfully',
            'data': zone.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/zones/<int:zone_id>', methods=['GET'])
@require_auth
def get_zone(zone_id):
    """Get specific zone details"""
    try:
        zone = GeolocationZone.query.get(zone_id)
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        return jsonify({
            'success': True,
            'data': zone.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/zones/<int:zone_id>', methods=['PUT'])
@require_auth
def update_zone(zone_id):
    """Update a zone"""
    try:
        zone = GeolocationZone.query.get(zone_id)
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            zone.name = data['name']
        if 'description' in data:
            zone.description = data['description']
        if 'latitude' in data:
            zone.latitude = data['latitude']
        if 'longitude' in data:
            zone.longitude = data['longitude']
        if 'radius_meters' in data:
            zone.radius_meters = int(data['radius_meters'])
        if 'is_active' in data:
            zone.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Zone updated successfully',
            'data': zone.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/zones/<int:zone_id>', methods=['DELETE'])
@require_auth
def delete_zone(zone_id):
    """Delete a zone"""
    try:
        zone = GeolocationZone.query.get(zone_id)
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        zone.is_active = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Zone deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== STAFF ZONE AUTHORIZATION =====

@geolocation_bp.route('/staff/<int:staff_id>/authorized-zones', methods=['GET'])
@require_auth
def get_staff_authorized_zones(staff_id):
    """Get authorized zones for a staff member"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        authorized = AuthorizedZone.query.filter_by(
            staff_id=staff_id,
            is_authorized=True
        ).all()
        
        return jsonify({
            'success': True,
            'data': [az.to_dict() for az in authorized]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/staff/<int:staff_id>/authorize-zone', methods=['POST'])
@require_auth
def authorize_staff_zone(staff_id):
    """Authorize a staff member for a zone"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        data = request.get_json()
        
        if not data.get('zone_id'):
            return jsonify({'success': False, 'error': 'zone_id required'}), 400
        
        zone = GeolocationZone.query.get(data['zone_id'])
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        # Check if authorization already exists
        existing = AuthorizedZone.query.filter_by(
            staff_id=staff_id,
            zone_id=data['zone_id']
        ).first()
        
        if existing:
            existing.is_authorized = True
            db.session.commit()
            return jsonify({
                'success': True,
                'message': 'Staff zone authorization updated',
                'data': existing.to_dict()
            }), 200
        
        auth = AuthorizedZone(
            staff_id=staff_id,
            zone_id=data['zone_id']
        )
        
        db.session.add(auth)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Zone authorized for staff',
            'data': auth.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/staff/<int:staff_id>/revoke-zone/<int:zone_id>', methods=['DELETE'])
@require_auth
def revoke_staff_zone(staff_id, zone_id):
    """Revoke zone authorization for a staff member"""
    try:
        auth = AuthorizedZone.query.filter_by(
            staff_id=staff_id,
            zone_id=zone_id
        ).first()
        
        if not auth:
            return jsonify({'success': False, 'error': 'Authorization not found'}), 404
        
        auth.is_authorized = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Zone authorization revoked'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== GEOLOCATION CHECK-IN/CHECK-OUT =====

@geolocation_bp.route('/check', methods=['POST'])
@require_auth
def record_geolocation_check():
    """
    Record geolocation check during check-in/check-out
    Verifies if staff is within authorized zone
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['attendance_id', 'staff_id', 'latitude', 'longitude', 'check_type']
        if not all(field in data for field in required):
            return jsonify({'success': False, 'error': 'Missing required fields'}), 400
        
        attendance = Attendance.query.get(data['attendance_id'])
        if not attendance:
            return jsonify({'success': False, 'error': 'Attendance record not found'}), 404
        
        staff = Staff.query.get(data['staff_id'])
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        # Get authorized zones for staff
        authorized_zones = AuthorizedZone.query.filter_by(
            staff_id=data['staff_id'],
            is_authorized=True
        ).all()
        
        if not authorized_zones:
            return jsonify({
                'success': False,
                'error': 'Staff has no authorized zones'
            }), 403
        
        # Find closest zone and check if within any authorized zone
        user_lat = float(data['latitude'])
        user_lon = float(data['longitude'])
        
        is_within_zone = False
        closest_zone = None
        closest_distance = float('inf')
        
        for auth_zone in authorized_zones:
            zone = auth_zone.zone
            distance = haversine_distance(
                user_lat, user_lon,
                float(zone.latitude), float(zone.longitude)
            )
            
            if distance < closest_distance:
                closest_distance = distance
                closest_zone = zone
            
            if distance <= zone.radius_meters:
                is_within_zone = True
        
        # Create geolocation check record
        geo_check = GeolocationCheck(
            attendance_id=data['attendance_id'],
            staff_id=data['staff_id'],
            latitude=user_lat,
            longitude=user_lon,
            zone_id=closest_zone.id if closest_zone else None,
            distance_from_zone_meters=closest_distance if closest_distance != float('inf') else None,
            is_within_zone=is_within_zone,
            check_type=data['check_type']
        )
        
        db.session.add(geo_check)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'is_within_zone': is_within_zone,
            'message': 'Location verified' if is_within_zone else 'Location outside authorized zone',
            'closest_zone': closest_zone.to_dict() if closest_zone else None,
            'distance_meters': closest_distance if closest_distance != float('inf') else None,
            'data': geo_check.to_dict()
        }), 201 if is_within_zone else 403
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/verify-location/<int:staff_id>', methods=['POST'])
@require_auth
def verify_location(staff_id):
    """Verify if staff is within any authorized zone"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        data = request.get_json()
        
        if 'latitude' not in data or 'longitude' not in data:
            return jsonify({'success': False, 'error': 'latitude and longitude required'}), 400
        
        user_lat = float(data['latitude'])
        user_lon = float(data['longitude'])
        
        # Get authorized zones
        authorized_zones = AuthorizedZone.query.filter_by(
            staff_id=staff_id,
            is_authorized=True
        ).all()
        
        if not authorized_zones:
            return jsonify({
                'success': False,
                'verified': False,
                'message': 'No authorized zones configured'
            }), 200
        
        # Check all zones
        zones_check = []
        is_authorized = False
        
        for auth_zone in authorized_zones:
            zone = auth_zone.zone
            distance = haversine_distance(
                user_lat, user_lon,
                float(zone.latitude), float(zone.longitude)
            )
            
            within = distance <= zone.radius_meters
            is_authorized = is_authorized or within
            
            zones_check.append({
                'zone_id': zone.id,
                'zone_name': zone.name,
                'distance_meters': round(distance, 2),
                'radius_meters': zone.radius_meters,
                'within_zone': within
            })
        
        return jsonify({
            'success': True,
            'verified': is_authorized,
            'message': 'Location verified' if is_authorized else 'Not in any authorized zone',
            'zones_check': zones_check
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== GEOLOCATION REPORTS =====

@geolocation_bp.route('/report/unauthorized-locations', methods=['GET'])
@require_auth
def get_unauthorized_locations_report():
    """Get report of check-ins/check-outs outside authorized zones"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'success': False, 'error': 'start_date and end_date required'}), 400
        
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get all geolocation checks outside zones
        unauthorized = GeolocationCheck.query.filter(
            GeolocationCheck.is_within_zone == False,
            Attendance.date.between(start, end)
        ).join(Attendance).all()
        
        report = []
        for check in unauthorized:
            staff = check.staff
            report.append({
                'staff_id': staff.id,
                'staff_name': f"{staff.first_name} {staff.last_name}",
                'date': str(check.attendance.date),
                'check_type': check.check_type,
                'latitude': float(check.latitude),
                'longitude': float(check.longitude),
                'distance_from_zone_meters': float(check.distance_from_zone_meters) if check.distance_from_zone_meters else None,
                'timestamp': str(check.created_at)
            })
        
        return jsonify({
            'success': True,
            'total_violations': len(report),
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@geolocation_bp.route('/report/zone-usage', methods=['GET'])
@require_auth
def get_zone_usage_report():
    """Get zone usage statistics"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        if not start_date or not end_date:
            return jsonify({'success': False, 'error': 'start_date and end_date required'}), 400
        
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get all zones with check count
        zones = GeolocationZone.query.all()
        
        report = []
        for zone in zones:
            checks = GeolocationCheck.query.filter(
                GeolocationCheck.zone_id == zone.id,
                GeolocationCheck.is_within_zone == True,
                Attendance.date.between(start, end)
            ).join(Attendance).count()
            
            report.append({
                'zone_id': zone.id,
                'zone_name': zone.name,
                'check_count': checks,
                'authorized_staff_count': AuthorizedZone.query.filter(
                    AuthorizedZone.zone_id == zone.id,
                    AuthorizedZone.is_authorized == True
                ).count()
            })
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
