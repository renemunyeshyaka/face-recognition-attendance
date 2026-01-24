"""
Authentication API Blueprint
Handles user signup, signin, email verification, and OTP-based 2FA
"""
from flask import Blueprint, request, jsonify, current_app, url_for
from models import db, User, ActivationToken, OTPToken, Staff
from email_service import send_activation_email, send_otp_email
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
import secrets
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def generate_otp():
    """Generate 6-digit OTP code"""
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])

def generate_token():
    """Generate secure random token for email activation"""
    return secrets.token_urlsafe(32)

def is_valid_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """
    Register new user account
    
    Request Body:
        {
            "email": "user@example.com",
            "password": "SecurePassword123",
            "staff_id": 1 (optional - to link with existing staff record)
        }
    
    Returns:
        {
            "success": true,
            "message": "Account created. Please check your email for activation link.",
            "user_id": 1
        }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({
                'success': False,
                'error': 'Email and password are required'
            }), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        staff_id = data.get('staff_id')
        
        # Validate email format
        if not is_valid_email(email):
            return jsonify({
                'success': False,
                'error': 'Invalid email format'
            }), 400
        
        # Validate password strength
        if len(password) < 8:
            return jsonify({
                'success': False,
                'error': 'Password must be at least 8 characters long'
            }), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return jsonify({
                'success': False,
                'error': 'Email already registered'
            }), 409
        
        # Validate staff_id if provided
        if staff_id:
            staff = Staff.query.get(staff_id)
            if not staff:
                return jsonify({
                    'success': False,
                    'error': f'Staff with ID {staff_id} not found'
                }), 404
            
            # Check if staff already has a user account
            existing_user_for_staff = User.query.filter_by(staff_id=staff_id).first()
            if existing_user_for_staff:
                return jsonify({
                    'success': False,
                    'error': 'This staff member already has a user account'
                }), 409
        
        # Create new user
        password_hash = generate_password_hash(password)
        new_user = User(
            email=email,
            password_hash=password_hash,
            staff_id=staff_id,
            is_active=False,
            is_verified=False
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # Generate activation token
        token = generate_token()
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        activation_token = ActivationToken(
            user_id=new_user.id,
            token=token,
            expires_at=expires_at
        )
        
        db.session.add(activation_token)
        db.session.commit()
        
        # Send activation email
        activation_link = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/activate?token={token}"
        email_result = send_activation_email(email, activation_link)
        
        return jsonify({
            'success': True,
            'message': 'Account created. Please check your email for activation link.',
            'user_id': new_user.id,
            'email_sent': email_result['success']
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Signup failed: {str(e)}'
        }), 500

@auth_bp.route('/activate', methods=['POST'])
def activate_account():
    """
    Activate user account using token from email
    
    Request Body:
        {
            "token": "activation_token_from_email"
        }
    
    Returns:
        {
            "success": true,
            "message": "Account activated successfully"
        }
    """
    try:
        data = request.get_json()
        token = data.get('token')
        
        if not token:
            return jsonify({
                'success': False,
                'error': 'Activation token is required'
            }), 400
        
        # Find activation token
        activation_token = ActivationToken.query.filter_by(token=token, is_used=False).first()
        
        if not activation_token:
            return jsonify({
                'success': False,
                'error': 'Invalid or already used activation token'
            }), 400
        
        # Check if token expired
        if datetime.utcnow() > activation_token.expires_at:
            return jsonify({
                'success': False,
                'error': 'Activation token has expired'
            }), 400
        
        # Activate user
        user = User.query.get(activation_token.user_id)
        user.is_verified = True
        user.is_active = True
        
        # Mark token as used
        activation_token.is_used = True
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Account activated successfully. You can now log in.'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Activation failed: {str(e)}'
        }), 500

@auth_bp.route('/signin', methods=['POST'])
def signin():
    """
    Step 1 of login: Verify email and password, send OTP
    
    Request Body:
        {
            "email": "user@example.com",
            "password": "SecurePassword123"
        }
    
    Returns:
        {
            "success": true,
            "message": "OTP sent to your email",
            "user_id": 1,
            "requires_otp": true
        }
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({
                'success': False,
                'error': 'Email and password are required'
            }), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        # Find user
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'Invalid email or password'
            }), 401
        
        # Check if account is activated
        if not user.is_active or not user.is_verified:
            return jsonify({
                'success': False,
                'error': 'Account not activated. Please check your email for activation link.'
            }), 403
        
        # Verify password
        if not check_password_hash(user.password_hash, password):
            return jsonify({
                'success': False,
                'error': 'Invalid email or password'
            }), 401
        
        # Generate OTP
        otp_code = generate_otp()
        expires_at = datetime.utcnow() + timedelta(minutes=10)
        
        otp_token = OTPToken(
            user_id=user.id,
            otp_code=otp_code,
            expires_at=expires_at
        )
        
        db.session.add(otp_token)
        db.session.commit()
        
        # Send OTP email
        email_result = send_otp_email(email, otp_code)
        
        return jsonify({
            'success': True,
            'message': 'OTP sent to your email. Please verify to complete login.',
            'user_id': user.id,
            'requires_otp': True,
            'email_sent': email_result['success']
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Login failed: {str(e)}'
        }), 500

@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    """
    Step 2 of login: Verify OTP and issue JWT tokens
    
    Request Body:
        {
            "user_id": 1,
            "otp_code": "123456"
        }
    
    Returns:
        {
            "success": true,
            "message": "Login successful",
            "access_token": "jwt_access_token",
            "refresh_token": "jwt_refresh_token",
            "user": {...}
        }
    """
    try:
        data = request.get_json()
        
        if not data or not data.get('user_id') or not data.get('otp_code'):
            return jsonify({
                'success': False,
                'error': 'User ID and OTP code are required'
            }), 400
        
        user_id = data['user_id']
        otp_code = data['otp_code'].strip()
        
        # Find valid OTP
        otp_token = OTPToken.query.filter_by(
            user_id=user_id,
            otp_code=otp_code,
            is_used=False
        ).order_by(OTPToken.created_at.desc()).first()
        
        if not otp_token:
            return jsonify({
                'success': False,
                'error': 'Invalid OTP code'
            }), 401
        
        # Check if OTP expired
        if datetime.utcnow() > otp_token.expires_at:
            return jsonify({
                'success': False,
                'error': 'OTP has expired. Please request a new one.'
            }), 401
        
        # Mark OTP as used
        otp_token.is_used = True
        
        # Update last login
        user = User.query.get(user_id)
        user.last_login = datetime.utcnow()
        
        db.session.commit()
        
        # Generate JWT tokens
        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))
        
        # Get user info with staff details
        user_info = user.to_dict()
        if user.staff_id:
            staff = Staff.query.get(user.staff_id)
            if staff:
                user_info['staff'] = staff.to_dict()
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user_info
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'OTP verification failed: {str(e)}'
        }), 500

@auth_bp.route('/resend-otp', methods=['POST'])
def resend_otp():
    """
    Resend OTP code to user's email
    
    Request Body:
        {
            "user_id": 1
        }
    
    Returns:
        {
            "success": true,
            "message": "New OTP sent to your email"
        }
    """
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        
        if not user_id:
            return jsonify({
                'success': False,
                'error': 'User ID is required'
            }), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Generate new OTP
        otp_code = generate_otp()
        expires_at = datetime.utcnow() + timedelta(minutes=10)
        
        otp_token = OTPToken(
            user_id=user.id,
            otp_code=otp_code,
            expires_at=expires_at
        )
        
        db.session.add(otp_token)
        db.session.commit()
        
        # Send OTP email
        email_result = send_otp_email(user.email, otp_code)
        
        return jsonify({
            'success': True,
            'message': 'New OTP sent to your email',
            'email_sent': email_result['success']
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Failed to resend OTP: {str(e)}'
        }), 500

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """
    Refresh access token using refresh token
    
    Returns:
        {
            "success": true,
            "access_token": "new_jwt_access_token"
        }
    """
    try:
        current_user_id = get_jwt_identity()
        new_access_token = create_access_token(identity=current_user_id)
        
        return jsonify({
            'success': True,
            'access_token': new_access_token
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Token refresh failed: {str(e)}'
        }), 500

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """
    Get current authenticated user information
    
    Returns:
        {
            "success": true,
            "user": {...}
        }
    """
    try:
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        user_info = user.to_dict()
        if user.staff_id:
            staff = Staff.query.get(user.staff_id)
            if staff:
                user_info['staff'] = staff.to_dict()
        
        return jsonify({
            'success': True,
            'user': user_info
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to get user info: {str(e)}'
        }), 500

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    Logout current user (client should delete tokens)
    
    Returns:
        {
            "success": true,
            "message": "Logged out successfully"
        }
    """
    # In a production app, you might want to blacklist the token
    return jsonify({
        'success': True,
        'message': 'Logged out successfully. Please delete your tokens.'
    }), 200

@auth_bp.route('/resend-activation', methods=['POST'])
def resend_activation():
    """
    Resend activation email to unverified user
    
    Request Body:
        {
            "email": "user@example.com"
        }
    
    Returns:
        {
            "success": true,
            "message": "Activation email sent"
        }
    """
    try:
        data = request.get_json()
        email = data.get('email', '').lower().strip()
        
        if not email:
            return jsonify({
                'success': False,
                'error': 'Email is required'
            }), 400
        
        user = User.query.filter_by(email=email).first()
        
        if not user:
            # Don't reveal if user exists or not for security
            return jsonify({
                'success': True,
                'message': 'If the email exists and is not verified, an activation link will be sent.'
            }), 200
        
        if user.is_verified:
            return jsonify({
                'success': False,
                'error': 'Account is already verified'
            }), 400
        
        # Generate new activation token
        token = generate_token()
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        activation_token = ActivationToken(
            user_id=user.id,
            token=token,
            expires_at=expires_at
        )
        
        db.session.add(activation_token)
        db.session.commit()
        
        # Send activation email
        activation_link = f"{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/activate?token={token}"
        send_activation_email(email, activation_link)
        
        return jsonify({
            'success': True,
            'message': 'Activation email sent. Please check your inbox.'
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': f'Failed to resend activation: {str(e)}'
        }), 500
