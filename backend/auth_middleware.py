"""
Authentication middleware and decorators for route protection
"""
from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models import User, StaffRole, Role

def login_required(fn):
    """
    Decorator to require JWT authentication for routes
    
    Usage:
        @app.route('/protected')
        @login_required
        def protected_route():
            return jsonify({'message': 'Access granted'})
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return fn(*args, **kwargs)
        except Exception as e:
            return jsonify({
                'success': False,
                'error': 'Authentication required',
                'message': str(e)
            }), 401
    return wrapper

def permission_required(permission_name):
    """
    Decorator to require specific permission for routes
    
    Args:
        permission_name: The permission to check (e.g., 'can_manage_staff')
    
    Usage:
        @app.route('/admin')
        @permission_required('can_manage_staff')
        def admin_route():
            return jsonify({'message': 'Admin access granted'})
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                current_user_id = get_jwt_identity()
                
                # Get user
                user = User.query.get(current_user_id)
                if not user or not user.is_active:
                    return jsonify({
                        'success': False,
                        'error': 'User account is not active'
                    }), 403
                
                # Check if user has the required permission
                if not user.staff_id:
                    return jsonify({
                        'success': False,
                        'error': 'User account is not linked to a staff member'
                    }), 403
                
                # Get user's roles
                staff_roles = StaffRole.query.filter_by(staff_id=user.staff_id).all()
                
                if not staff_roles:
                    return jsonify({
                        'success': False,
                        'error': 'No roles assigned to user'
                    }), 403
                
                # Check if any role has the required permission
                has_permission = False
                for staff_role in staff_roles:
                    role = Role.query.get(staff_role.role_id)
                    if role and permission_name in role.permissions:
                        has_permission = True
                        break
                
                if not has_permission:
                    return jsonify({
                        'success': False,
                        'error': f'Permission denied: {permission_name} required'
                    }), 403
                
                return fn(*args, **kwargs)
            
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': 'Authorization failed',
                    'message': str(e)
                }), 401
        
        return wrapper
    return decorator

def role_required(*role_names):
    """
    Decorator to require specific role(s) for routes
    
    Args:
        role_names: One or more role names (e.g., 'admin', 'hr', 'supervisor')
    
    Usage:
        @app.route('/admin')
        @role_required('admin', 'hr')
        def admin_route():
            return jsonify({'message': 'Admin or HR access granted'})
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                current_user_id = get_jwt_identity()
                
                # Get user
                user = User.query.get(current_user_id)
                if not user or not user.is_active:
                    return jsonify({
                        'success': False,
                        'error': 'User account is not active'
                    }), 403
                
                # Check if user has staff account
                if not user.staff_id:
                    return jsonify({
                        'success': False,
                        'error': 'User account is not linked to a staff member'
                    }), 403
                
                # Get user's roles
                staff_roles = StaffRole.query.filter_by(staff_id=user.staff_id).all()
                
                if not staff_roles:
                    return jsonify({
                        'success': False,
                        'error': 'No roles assigned to user'
                    }), 403
                
                # Check if user has any of the required roles
                user_role_names = []
                for staff_role in staff_roles:
                    role = Role.query.get(staff_role.role_id)
                    if role:
                        user_role_names.append(role.name.lower())
                
                has_role = any(role_name.lower() in user_role_names for role_name in role_names)
                
                if not has_role:
                    return jsonify({
                        'success': False,
                        'error': f'Role required: {", ".join(role_names)}'
                    }), 403
                
                return fn(*args, **kwargs)
            
            except Exception as e:
                return jsonify({
                    'success': False,
                    'error': 'Authorization failed',
                    'message': str(e)
                }), 401
        
        return wrapper
    return decorator

def get_current_user():
    """
    Helper function to get current authenticated user
    
    Returns:
        User object or None
    """
    try:
        verify_jwt_in_request()
        current_user_id = get_jwt_identity()
        return User.query.get(current_user_id)
    except:
        return None

def check_user_permission(user_id, permission_name):
    """
    Check if a user has a specific permission
    
    Args:
        user_id: User ID to check
        permission_name: Permission to check
    
    Returns:
        bool: True if user has permission, False otherwise
    """
    try:
        user = User.query.get(user_id)
        if not user or not user.is_active or not user.staff_id:
            return False
        
        # Get user's roles
        staff_roles = StaffRole.query.filter_by(staff_id=user.staff_id).all()
        
        # Check if any role has the required permission
        for staff_role in staff_roles:
            role = Role.query.get(staff_role.role_id)
            if role and permission_name in role.permissions:
                return True
        
        return False
    except:
        return False
