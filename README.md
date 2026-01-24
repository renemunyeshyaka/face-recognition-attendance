# Modern Face Recognition Attendance

# Key Features Implemented

## Core Features
1. **Authentication & Authorization**: JWT-based login/signup system with OTP-based two-factor authentication, email verification, protected routes, and role-based permissions
2. **User Management**: Admin dashboard for complete CRUD operations on staff and user accounts, including activation, deactivation, and verification controls
3. **Face Registration**: Capture and store face encodings securely
4. **Daily Attendance**: Mandatory morning and evening checks with face verification
5. **Random Verification**: Company-requested random checks with real-time face recognition
6. **Meal Management**: Track meal deductions automatically
7. **Payment Calculation**: Daily/weekly payment with meal deductions
8. **Staff Database**: Complete staff information management with role assignments

## Advanced Features
9. **Real-time Verification**: Face verification during all attendance checks
10. **Reporting & Analytics**: Daily attendance reports, payment calculations, and custom reports
11. **Schedule & Shifts Management**: Regular hours, overtime tracking, multiple shifts (day/night), tardiness monitoring, absence tracking, early departure alerts
12. **Geolocation Verification**: Verify clock-ins on work site and block unauthorized zone entries
13. **Leave Management**: Leave requests, approvals, and balance tracking
14. **Notifications System**: Real-time notifications panel with unread count badge and customizable notification preferences
15. **Offline Mode**: Support for offline attendance with sync capabilities
16. **Roles & Permissions**: Admin, manager, and staff roles with granular permissions







# Security Considerations

1. Face encodings stored securely
2. All attendance requires face verification
3. Database indexes for performance
4. Input validation and error handling
5. Secure API endpoints

This system provides a comprehensive solution for face-recognition based attendance tracking with automated payment calculations and meal management.

---

## 📚 Documentation

- **[IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)** - Detailed guide for Schedule & Shifts and Geolocation features
- **[FEATURES_SUMMARY.md](FEATURES_SUMMARY.md)** - Overview of all new features and changes
- **[ENVIRONMENT_VARIABLES.md](ENVIRONMENT_VARIABLES.md)** - All backend environment variables
- **[DEV_TIPS.md](DEV_TIPS.md)** - Local development tips and proxy usage

## 🚀 Quick Start

### 1) Backend setup
```bash
# From repo root
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Create and edit .env with your secrets
cp .env.example .env
# Run backend
python app.py
```

### 2) Frontend setup
```bash
cd ../frontend
npm install
# Dev proxy forwards /api to http://localhost:5000
npm start
```

### 3) Database (optional local Postgres)
```bash
psql -U username -d attendance_db -f database/init.sql
```

## 📋 Available APIs

### Core Features
- Staff Registration & Management
- Attendance Tracking
- Face Recognition
- Payment Calculation
- Meal Management

### New Features (v2.0)
- [Shift & Schedule Management](/IMPLEMENTATION_GUIDE.md#shifts-management)
- [Geolocation Verification](/IMPLEMENTATION_GUIDE.md#geolocation-management)
