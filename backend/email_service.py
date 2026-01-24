"""
Email service for sending activation links and OTP codes
Supports both SMTP and console output for development
"""
from flask_mail import Mail, Message
from flask import current_app
import os

mail = Mail()

def init_mail(app):
    """Initialize Flask-Mail with app configuration"""
    mail.init_app(app)

def send_activation_email(user_email, activation_link):
    """
    Send account activation email with verification link
    
    Args:
        user_email: Recipient email address
        activation_link: Full URL for account activation
    
    Returns:
        dict: {'success': bool, 'message': str}
    """
    try:
        # Check if email is configured
        if not current_app.config.get('MAIL_SERVER'):
            # Development mode - print to console
            print("\n" + "="*60)
            print("📧 ACTIVATION EMAIL (Development Mode)")
            print("="*60)
            print(f"To: {user_email}")
            print(f"Subject: Activate Your Account")
            print("-"*60)
            print(f"Welcome! Please activate your account by clicking the link below:")
            print(f"\n{activation_link}\n")
            print("This link will expire in 24 hours.")
            print("="*60 + "\n")
            return {'success': True, 'message': 'Activation email sent (console output in development mode)'}
        
        # Production mode - send actual email
        msg = Message(
            subject='Activate Your Account - Face Recognition Attendance',
            recipients=[user_email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
                <h2 style="color: #2c3e50;">Welcome to Face Recognition Attendance System!</h2>
                <p>Thank you for registering. Please activate your account by clicking the button below:</p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{activation_link}" 
                       style="background-color: #3498db; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Activate Account
                    </a>
                </div>
                <p>Or copy and paste this link into your browser:</p>
                <p style="word-break: break-all; background: #f4f4f4; padding: 10px; border-radius: 3px;">
                    {activation_link}
                </p>
                <p style="color: #e74c3c; margin-top: 20px;">
                    <strong>Note:</strong> This link will expire in 24 hours.
                </p>
                <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                <p style="font-size: 12px; color: #7f8c8d;">
                    If you didn't create an account, please ignore this email.
                </p>
            </div>
        </body>
        </html>
        """
        
        mail.send(msg)
        return {'success': True, 'message': 'Activation email sent successfully'}
    
    except Exception as e:
        print(f"Error sending activation email: {str(e)}")
        return {'success': False, 'message': f'Failed to send email: {str(e)}'}

def send_otp_email(user_email, otp_code):
    """
    Send OTP code for two-factor authentication
    
    Args:
        user_email: Recipient email address
        otp_code: 6-digit OTP code
    
    Returns:
        dict: {'success': bool, 'message': str}
    """
    try:
        # Check if email is configured
        if not current_app.config.get('MAIL_SERVER'):
            # Development mode - print to console
            print("\n" + "="*60)
            print("🔐 OTP CODE (Development Mode)")
            print("="*60)
            print(f"To: {user_email}")
            print(f"Subject: Your Login OTP Code")
            print("-"*60)
            print(f"Your OTP Code: {otp_code}")
            print("\nThis code will expire in 10 minutes.")
            print("="*60 + "\n")
            return {'success': True, 'message': 'OTP sent (console output in development mode)'}
        
        # Production mode - send actual email
        msg = Message(
            subject='Your Login OTP Code - Face Recognition Attendance',
            recipients=[user_email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
                <h2 style="color: #2c3e50;">Login Verification Code</h2>
                <p>You are attempting to sign in to your account. Use the code below to complete your login:</p>
                <div style="text-align: center; margin: 30px 0; padding: 20px; background: #f8f9fa; border-radius: 5px;">
                    <span style="font-size: 32px; font-weight: bold; letter-spacing: 8px; color: #2c3e50;">
                        {otp_code}
                    </span>
                </div>
                <p style="color: #e74c3c;">
                    <strong>Important:</strong> This code will expire in 10 minutes.
                </p>
                <p style="margin-top: 20px;">
                    For your security, do not share this code with anyone.
                </p>
                <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                <p style="font-size: 12px; color: #7f8c8d;">
                    If you didn't request this code, please secure your account immediately.
                </p>
            </div>
        </body>
        </html>
        """
        
        mail.send(msg)
        return {'success': True, 'message': 'OTP sent successfully'}
    
    except Exception as e:
        print(f"Error sending OTP email: {str(e)}")
        return {'success': False, 'message': f'Failed to send OTP: {str(e)}'}

def send_password_reset_email(user_email, reset_link):
    """
    Send password reset email with reset link
    
    Args:
        user_email: Recipient email address
        reset_link: Full URL for password reset
    
    Returns:
        dict: {'success': bool, 'message': str}
    """
    try:
        # Check if email is configured
        if not current_app.config.get('MAIL_SERVER'):
            # Development mode - print to console
            print("\n" + "="*60)
            print("🔑 PASSWORD RESET (Development Mode)")
            print("="*60)
            print(f"To: {user_email}")
            print(f"Subject: Reset Your Password")
            print("-"*60)
            print(f"Click the link below to reset your password:")
            print(f"\n{reset_link}\n")
            print("This link will expire in 1 hour.")
            print("="*60 + "\n")
            return {'success': True, 'message': 'Password reset email sent (console output in development mode)'}
        
        # Production mode - send actual email
        msg = Message(
            subject='Reset Your Password - Face Recognition Attendance',
            recipients=[user_email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        msg.html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 5px;">
                <h2 style="color: #2c3e50;">Password Reset Request</h2>
                <p>We received a request to reset your password. Click the button below to proceed:</p>
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_link}" 
                       style="background-color: #e74c3c; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Reset Password
                    </a>
                </div>
                <p>Or copy and paste this link into your browser:</p>
                <p style="word-break: break-all; background: #f4f4f4; padding: 10px; border-radius: 3px;">
                    {reset_link}
                </p>
                <p style="color: #e74c3c; margin-top: 20px;">
                    <strong>Note:</strong> This link will expire in 1 hour.
                </p>
                <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                <p style="font-size: 12px; color: #7f8c8d;">
                    If you didn't request this, please ignore this email and your password will remain unchanged.
                </p>
            </div>
        </body>
        </html>
        """
        
        mail.send(msg)
        return {'success': True, 'message': 'Password reset email sent successfully'}
    
    except Exception as e:
        print(f"Error sending password reset email: {str(e)}")
        return {'success': False, 'message': f'Failed to send email: {str(e)}'}
