"""
User Roles and Permissions Management API
Handles user hierarchies and access control
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db, Role, StaffRole, Staff
from functools import wraps

roles_bp = Blueprint('roles', __name__, url_prefix='/api/roles')

def require_auth(f):
    """Decorator for endpoint authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # TODO: Implement proper authentication
        return f(*args, **kwargs)
    return decorated_function

# Default role permissions structure
DEFAULT_ROLES = {
    'admin': {
        'can_manage_staff': True,
        'can_manage_roles': True,
        'can_approve_leave': True,
        'can_approve_permissions': True,
        'can_view_all_records': True,
        'can_generate_reports': True,
        'can_manage_shifts': True,
        'can_manage_zones': True,
        'can_send_notifications': True,
        'can_configure_system': True
    },
    'hr': {
        'can_manage_staff': True,
        'can_manage_roles': False,
        'can_approve_leave': True,
        'can_approve_permissions': True,
        'can_view_all_records': True,
        'can_generate_reports': True,
        'can_manage_shifts': True,
        'can_manage_zones': False,
        'can_send_notifications': True,
        'can_configure_system': False
    },
    'supervisor': {
        'can_manage_staff': False,
        'can_manage_roles': False,
        'can_approve_leave': True,
        'can_approve_permissions': True,
        'can_view_all_records': False,
        'can_view_team_records': True,
        'can_generate_reports': True,
        'can_manage_shifts': False,
        'can_manage_zones': False,
        'can_send_notifications': False,
        'can_configure_system': False
    },
    'employee': {
        'can_manage_staff': False,
        'can_manage_roles': False,
        'can_approve_leave': False,
        'can_approve_permissions': False,
        'can_view_own_records': True,
        'can_request_leave': True,
        'can_request_permissions': True,
        'can_generate_reports': False,
        'can_manage_shifts': False,
        'can_manage_zones': False,
        'can_send_notifications': False,
        'can_configure_system': False
    }
}

# ===== ROLE MANAGEMENT =====

@roles_bp.route('/init', methods=['POST'])
@require_auth
def initialize_default_roles():
    """Initialize default roles in database"""
    try:
        # Check if roles already exist
        existing_roles = Role.query.count()
        if existing_roles > 0:
            return jsonify({
                'success': False,
                'error': 'Roles already initialized',
                'count': existing_roles
            }), 400
        
        # Create default roles
        for role_name, permissions in DEFAULT_ROLES.items():
            role = Role(
                name=role_name,
                description=f'{role_name.capitalize()} role',
                permissions=permissions,
                is_active=True
            )
            db.session.add(role)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Default roles initialized successfully',
            'roles_created': len(DEFAULT_ROLES)
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/', methods=['GET'])
@require_auth
def get_roles():
    """Get all roles"""
    try:
        roles = Role.query.filter_by(is_active=True).all()
        
        return jsonify({
            'success': True,
            'data': [role.to_dict() for role in roles]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/<int:role_id>', methods=['GET'])
@require_auth
def get_role(role_id):
    """Get specific role"""
    try:
        role = Role.query.get(role_id)
        if not role:
            return jsonify({'success': False, 'error': 'Role not found'}), 404
        
        return jsonify({
            'success': True,
            'data': role.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/', methods=['POST'])
@require_auth
def create_role():
    """Create a new role"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'success': False, 'error': 'Role name is required'}), 400
        
        # Check if role already exists
        existing = Role.query.filter_by(name=data['name']).first()
        if existing:
            return jsonify({'success': False, 'error': 'Role already exists'}), 400
        
        role = Role(
            name=data['name'],
            description=data.get('description'),
            permissions=data.get('permissions', {}),
            is_active=True
        )
        
        db.session.add(role)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Role created successfully',
            'data': role.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/<int:role_id>', methods=['PUT'])
@require_auth
def update_role(role_id):
    """Update a role"""
    try:
        role = Role.query.get(role_id)
        if not role:
            return jsonify({'success': False, 'error': 'Role not found'}), 404
        
        data = request.get_json()
        
        if 'description' in data:
            role.description = data['description']
        
        if 'permissions' in data:
            role.permissions = data['permissions']
        
        if 'is_active' in data:
            role.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Role updated successfully',
            'data': role.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== STAFF ROLE ASSIGNMENT =====

@roles_bp.route('/staff/<int:staff_id>/assign', methods=['POST'])
@require_auth
def assign_role_to_staff(staff_id):
    """Assign a role to staff member"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        data = request.get_json()
        
        if not data.get('role_id'):
            return jsonify({'success': False, 'error': 'role_id is required'}), 400
        
        role = Role.query.get(data['role_id'])
        if not role:
            return jsonify({'success': False, 'error': 'Role not found'}), 404
        
        # Check if assignment already exists
        existing = StaffRole.query.filter_by(
            staff_id=staff_id,
            role_id=data['role_id']
        ).first()
        
        if existing:
            if existing.is_active:
                return jsonify({'success': False, 'error': 'Staff already has this role'}), 400
            else:
                # Reactivate
                existing.is_active = True
                db.session.commit()
                return jsonify({
                    'success': True,
                    'message': 'Role reactivated for staff',
                    'data': existing.to_dict()
                }), 200
        
        # Create new assignment
        staff_role = StaffRole(
            staff_id=staff_id,
            role_id=data['role_id'],
            is_active=True
        )
        
        db.session.add(staff_role)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Role assigned successfully',
            'data': staff_role.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/staff/<int:staff_id>/roles', methods=['GET'])
@require_auth
def get_staff_roles(staff_id):
    """Get all roles assigned to a staff member"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        staff_roles = StaffRole.query.filter_by(
            staff_id=staff_id,
            is_active=True
        ).all()
        
        return jsonify({
            'success': True,
            'staff_name': f"{staff.first_name} {staff.last_name}",
            'data': [sr.to_dict() for sr in staff_roles]
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/staff/<int:staff_id>/remove/<int:role_id>', methods=['DELETE'])
@require_auth
def remove_role_from_staff(staff_id, role_id):
    """Remove a role from staff member"""
    try:
        staff_role = StaffRole.query.filter_by(
            staff_id=staff_id,
            role_id=role_id
        ).first()
        
        if not staff_role:
            return jsonify({'success': False, 'error': 'Assignment not found'}), 404
        
        staff_role.is_active = False
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Role removed from staff successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== PERMISSIONS CHECK =====

@roles_bp.route('/staff/<int:staff_id>/permissions', methods=['GET'])
@require_auth
def get_staff_permissions(staff_id):
    """Get all permissions for a staff member (merged from all roles)"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        staff_roles = StaffRole.query.filter_by(
            staff_id=staff_id,
            is_active=True
        ).all()
        
        # Merge permissions from all roles
        merged_permissions = {}
        
        for staff_role in staff_roles:
            role = staff_role.role
            for perm, value in role.permissions.items():
                # Use OR logic - if any role grants permission, staff has it
                merged_permissions[perm] = merged_permissions.get(perm, False) or value
        
        return jsonify({
            'success': True,
            'staff_id': staff_id,
            'staff_name': f"{staff.first_name} {staff.last_name}",
            'roles': [sr.role.name for sr in staff_roles],
            'permissions': merged_permissions
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/staff/<int:staff_id>/has-permission/<permission>', methods=['GET'])
@require_auth
def check_permission(staff_id, permission):
    """Check if staff has specific permission"""
    try:
        staff = Staff.query.get(staff_id)
        if not staff:
            return jsonify({'success': False, 'error': 'Staff not found'}), 404
        
        staff_roles = StaffRole.query.filter_by(
            staff_id=staff_id,
            is_active=True
        ).all()
        
        has_permission = False
        
        for staff_role in staff_roles:
            role = staff_role.role
            if role.permissions.get(permission, False):
                has_permission = True
                break
        
        return jsonify({
            'success': True,
            'staff_id': staff_id,
            'permission': permission,
            'has_permission': has_permission
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== REPORTS =====

@roles_bp.route('/report/staff-roles', methods=['GET'])
@require_auth
def staff_roles_report():
    """Get report of all staff and their roles"""
    try:
        all_staff = Staff.query.filter_by(is_active=True).all()
        
        report = {
            'total_staff': len(all_staff),
            'staff': []
        }
        
        for staff in all_staff:
            staff_roles = StaffRole.query.filter_by(
                staff_id=staff.id,
                is_active=True
            ).all()
            
            report['staff'].append({
                'staff_id': staff.id,
                'staff_name': f"{staff.first_name} {staff.last_name}",
                'email': staff.email,
                'roles': [sr.role.name for sr in staff_roles],
                'role_count': len(staff_roles)
            })
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@roles_bp.route('/report/role-distribution', methods=['GET'])
@require_auth
def role_distribution_report():
    """Get distribution of roles across staff"""
    try:
        roles = Role.query.filter_by(is_active=True).all()
        
        report = {
            'total_roles': len(roles),
            'roles': []
        }
        
        for role in roles:
            staff_count = StaffRole.query.filter_by(
                role_id=role.id,
                is_active=True
            ).count()
            
            report['roles'].append({
                'role_id': role.id,
                'role_name': role.name,
                'staff_count': staff_count,
                'permissions_count': len(role.permissions)
            })
        
        return jsonify({
            'success': True,
            'data': report
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
