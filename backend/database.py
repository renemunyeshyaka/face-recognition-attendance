from flask_sqlalchemy import SQLAlchemy
from models import db, Attendance, Staff

def init_db(app):
    """Initialize database"""
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        
        # Create indexes for performance
        from sqlalchemy import Index
        Index('idx_attendance_date', Attendance.date)
        Index('idx_attendance_staff_date', Attendance.staff_id, Attendance.date)
        Index('idx_staff_identity', Staff.identity_card)