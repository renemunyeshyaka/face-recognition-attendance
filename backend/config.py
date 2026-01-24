import os
from datetime import time
from urllib.parse import quote_plus

class Config:
    # Database
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_NAME = os.getenv('DB_NAME', 'kcoduyxv_attendance_db')
    DB_USER = os.getenv('DB_USER', 'kcoduyxv_attendance_admin')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'KaruhurA@1708')
    
    SQLALCHEMY_DATABASE_URI = f'postgresql://{DB_USER}:{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Face Recognition
    FACE_ENCODINGS_PATH = 'data/face_encodings'
    IMAGE_UPLOAD_PATH = 'data/uploads'
    
    # Company Settings
    WORK_START_TIME = time(8, 0)  # 8:00 AM
    WORK_END_TIME = time(17, 0)   # 5:00 PM
    MEAL_COST = 5.0  # Default meal cost
    
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')