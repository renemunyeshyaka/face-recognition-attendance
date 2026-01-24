"""
User Management API Blueprint
Handles CRUD operations for user accounts
"""
from flask import Blueprint, request, jsonify
from models import db, User, Staff, StaffRole, Role
from werkzeug.security import generate_password_hash
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

user_mgmt_bp = Blueprint('user_management', __name__, url_prefix='/api/users')

# ===== USER MANAGEMENT CRUD =====

@user_mgmt_bp.route('/', methods=['GET'])
@jwt_required()
def get_users():
    """Get all users with pagination and filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '', type=str)
        
        query = User.query
        
        # Filter by email or staff name
        if search:
            query = query.filter(
                db.or_(
                    User.email.ilike(f'%{search}%'),
                    Staff.first_name.ilike(f'%{search}%'),
                    Staff.last_name.ilike(f'%{search}%')
                )
            ).join(Staff, User.staff_id == Staff.id, isouter=True)
        
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        users_data = []
        for user in pagination.items:
            user_dict = user.to_dict()
            if user.staff:
                user_dict['staff_name'] = f"{user.staff.first_name} {user.staff.last_name}"
                user_dict['staff_email'] = user.staff.email
            users_data.append(user_dict)
        
        return jsonify({
            'success': True,
            'data': users_data,
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Get single user details"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        user_dict = user.to_dict()
        if user.staff:
            user_dict['staff_name'] = f"{user.staff.first_name} {user.staff.last_name}"
            user_dict['staff_email'] = user.staff.email
            user_dict['staff_phone'] = user.staff.phone
        
        return jsonify({'success': True, 'data': user_dict}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/', methods=['POST'])
@jwt_required()
def create_user():
    """Create new user account"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('email') or not data.get('password'):
            return jsonify({'success': False, 'error': 'Email and password required'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'success': False, 'error': 'User with this email already exists'}), 409
        
        # Create user
        user = User(
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            staff_id=data.get('staff_id'),
            is_active=data.get('is_active', True),
            is_verified=data.get('is_verified', False)
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User created successfully',
            'data': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """Update user account details"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'email' in data:
            # Check if new email is already taken
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != user_id:
                return jsonify({'success': False, 'error': 'Email already in use'}), 409
            user.email = data['email']
        
        if 'password' in data:
            user.password_hash = generate_password_hash(data['password'])
        
        if 'staff_id' in data:
            user.staff_id = data['staff_id']
        
        if 'is_active' in data:
            user.is_active = data['is_active']
        
        if 'is_verified' in data:
            user.is_verified = data['is_verified']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User updated successfully',
            'data': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """Delete user account"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User deleted successfully'
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/<int:user_id>/activate', methods=['PATCH'])
@jwt_required()
def activate_user(user_id):
    """Activate user account"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        user.is_active = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User activated',
            'data': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/<int:user_id>/deactivate', methods=['PATCH'])
@jwt_required()
def deactivate_user(user_id):
    """Deactivate user account"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        user.is_active = False
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User deactivated',
            'data': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@user_mgmt_bp.route('/<int:user_id>/verify', methods=['PATCH'])
@jwt_required()
def verify_user(user_id):
    """Mark user as verified"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        user.is_verified = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'User verified',
            'data': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
