# Implementation Guide: Schedule & Shifts + Geolocation Features

This document provides a comprehensive guide for implementing the new Schedule & Shifts Management and Geolocation features.

## 📋 Overview

Two major features have been added to the face-recognition attendance system:

1. **Schedule & Shifts Management** - Track shifts, tardiness, overtime, and absences
2. **Geolocation Verification** - Verify clock-ins are made at authorized work sites

## 🗄️ Database Changes

### New Tables Added

#### 1. **shifts** - Define working shifts
```sql
- id: Primary key
- name: Shift name (e.g., "Morning Shift", "Night Shift")
- start_time: Shift start time
- end_time: Shift end time
- shift_type: 'regular', 'night', 'flexible'
- description: Shift details
- is_active: Active status
```

#### 2. **staff_shifts** - Assign shifts to staff
```sql
- id: Primary key
- staff_id: Reference to staff
- shift_id: Reference to shift
- start_date: Assignment start date
- end_date: Assignment end date (NULL = ongoing)
- is_active: Active status
```

#### 3. **attendance_details** - Track tardiness, overtime, absences
```sql
- id: Primary key
- attendance_id: Reference to attendance record
- shift_id: Assigned shift
- check_in_time: Actual check-in time
- check_out_time: Actual check-out time
- scheduled_start: Shift start time
- scheduled_end: Shift end time
- tardiness_minutes: Minutes late
- early_departure_minutes: Minutes left early
- absence: Whether staff was absent
- status: 'present', 'absent', 'late', 'early_departure', 'partial'
- actual_work_hours: Calculated work hours
- overtime_hours: Hours beyond scheduled shift
- is_verified: Verification status
```

#### 4. **geolocation_zones** - Define authorized work zones
```sql
- id: Primary key
- name: Zone name
- description: Zone description
- latitude: Zone center latitude
- longitude: Zone center longitude
- radius_meters: Authorized radius in meters
- is_active: Active status
```

#### 5. **authorized_zones** - Assign zones to staff
```sql
- id: Primary key
- staff_id: Reference to staff
- zone_id: Reference to zone
- is_authorized: Authorization status
```

#### 6. **geolocation_checks** - Record location checks
```sql
- id: Primary key
- attendance_id: Reference to attendance
- staff_id: Reference to staff
- latitude: Check-in latitude
- longitude: Check-in longitude
- zone_id: Closest zone
- distance_from_zone_meters: Distance in meters
- is_within_zone: Whether within authorized zone
- check_type: 'check_in', 'check_out', 'random_check'
```

## 🚀 API Endpoints

### Shifts Management

#### 1. Get All Shifts
```bash
GET /api/shifts/
```
Returns all active shifts

#### 2. Create New Shift
```bash
POST /api/shifts/
Content-Type: application/json

{
  "name": "Morning Shift",
  "start_time": "08:00",
  "end_time": "17:00",
  "shift_type": "regular",
  "description": "Standard 9-hour working day"
}
```

#### 3. Get Staff Current Shift
```bash
GET /api/shifts/staff/{staff_id}/current
```
Returns the current active shift for a staff member

#### 4. Assign Shift to Staff
```bash
POST /api/shifts/staff/{staff_id}/assign
Content-Type: application/json

{
  "shift_id": 1,
  "start_date": "2026-01-15",
  "end_date": "2026-12-31"  // Optional, NULL means ongoing
}
```

#### 5. Get Staff Shift History
```bash
GET /api/shifts/staff/{staff_id}/history
```
Returns all past and current shifts for a staff member

#### 6. Record Attendance Details (with Tardiness)
```bash
POST /api/shifts/attendance/{attendance_id}/details
Content-Type: application/json

{
  "absence": false
}
```
Automatically calculates:
- Tardiness minutes
- Early departure minutes
- Work hours and overtime
- Attendance status

#### 7. Get Tardiness Report
```bash
GET /api/shifts/report/tardiness?start_date=2026-01-01&end_date=2026-01-31
```
Returns all late clock-ins for the period

#### 8. Get Overtime Report
```bash
GET /api/shifts/report/overtime?start_date=2026-01-01&end_date=2026-01-31
```
Returns all overtime hours recorded

### Geolocation Management

#### 1. Get All Zones
```bash
GET /api/geolocation/zones
```
Returns all active work zones

#### 2. Create New Zone
```bash
POST /api/geolocation/zones
Content-Type: application/json

{
  "name": "Main Office",
  "description": "Head office location",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "radius_meters": 100
}
```

#### 3. Get Staff Authorized Zones
```bash
GET /api/geolocation/staff/{staff_id}/authorized-zones
```
Returns zones where staff is authorized to work

#### 4. Authorize Staff for Zone
```bash
POST /api/geolocation/staff/{staff_id}/authorize-zone
Content-Type: application/json

{
  "zone_id": 1
}
```

#### 5. Verify Staff Location (Real-time)
```bash
POST /api/geolocation/verify-location/{staff_id}
Content-Type: application/json

{
  "latitude": 40.7130,
  "longitude": -74.0061
}
```
Response:
```json
{
  "success": true,
  "verified": true,
  "message": "Location verified",
  "zones_check": [
    {
      "zone_name": "Main Office",
      "distance_meters": 25.5,
      "radius_meters": 100,
      "within_zone": true
    }
  ]
}
```

#### 6. Record Geolocation Check (During Clock-in)
```bash
POST /api/geolocation/check
Content-Type: application/json

{
  "attendance_id": 123,
  "staff_id": 45,
  "latitude": 40.7130,
  "longitude": -74.0061,
  "check_type": "check_in"  // or "check_out", "random_check"
}
```

#### 7. Get Unauthorized Locations Report
```bash
GET /api/geolocation/report/unauthorized-locations?start_date=2026-01-01&end_date=2026-01-31
```
Returns all clock-ins outside authorized zones

#### 8. Get Zone Usage Report
```bash
GET /api/geolocation/report/zone-usage?start_date=2026-01-01&end_date=2026-01-31
```
Returns usage statistics for each zone

## 📱 Frontend Integration Examples

### React Component: Clock-in with Location

```jsx
// Get current location
const handleCheckIn = async () => {
  try {
    const position = await new Promise((resolve, reject) => {
      navigator.geolocation.getCurrentPosition(resolve, reject);
    });
    
    const { latitude, longitude } = position.coords;
    
    // Verify location first
    const locationCheck = await fetch('/api/geolocation/verify-location/45', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ latitude, longitude })
    });
    
    if (!locationCheck.json().verified) {
      alert('Location not in authorized zone!');
      return;
    }
    
    // Proceed with check-in
    // Then record geolocation check
    await fetch('/api/geolocation/check', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        attendance_id: attendanceId,
        staff_id: staffId,
        latitude,
        longitude,
        check_type: 'check_in'
      })
    });
  } catch (error) {
    console.error('Location error:', error);
  }
};
```

### React Component: Shift Display

```jsx
// Display staff shift
const [shift, setShift] = useState(null);

useEffect(() => {
  fetch(`/api/shifts/staff/45/current`)
    .then(r => r.json())
    .then(data => setShift(data.data));
}, []);

return (
  <div>
    <h3>Current Shift: {shift?.shift_name}</h3>
    <p>Start: {shift?.shift.start_time}</p>
    <p>End: {shift?.shift.end_time}</p>
  </div>
);
```

## 🔧 Implementation Steps

### Step 1: Database Setup
```bash
# Back up existing database
# Run migration
psql -U username -d attendance_db -f database/init.sql
```

### Step 2: Python Dependencies
```bash
# All dependencies already in requirements.txt
pip install -r backend/requirements.txt
```

### Step 3: Run Backend
```bash
cd backend
python app.py
```

### Step 4: Test Endpoints
```bash
# Test shifts
curl http://localhost:5000/api/shifts/

# Test geolocation
curl http://localhost:5000/api/geolocation/zones
```

## 📊 Key Features

### Shifts Management Features
✅ Create multiple shift types (regular, night, flexible)
✅ Assign shifts to staff with date ranges
✅ Automatically track tardiness (minutes late)
✅ Automatically track early departures
✅ Calculate actual work hours
✅ Track overtime hours
✅ Generate reports by date range
✅ Mark absences

### Geolocation Features
✅ Create authorized work zones with GPS coordinates
✅ Define zone radius in meters
✅ Authorize staff for specific zones
✅ Real-time location verification
✅ Block clock-ins outside authorized zones
✅ Record location data for compliance
✅ Distance calculation using Haversine formula
✅ Unauthorized location reports
✅ Zone usage analytics

## 🔐 Security Considerations

1. **Location Privacy**
   - Store coordinates with appropriate precision
   - Only admins can view location history
   - Consider legal implications of location tracking

2. **Shift Data**
   - Restrict shift modifications to admin
   - Audit trail for shift changes
   - Validate all date inputs

3. **API Security**
   - Implement proper authentication (currently TODO)
   - Rate limiting on geolocation endpoints
   - HTTPS in production

## 📈 Performance Optimization

1. **Database Indexes** - Already created on:
   - staff_shifts (staff_id, start_date)
   - attendance_details (attendance_id)
   - geolocation_zones (is_active)
   - geolocation_checks (staff_id, created_at)

2. **Query Optimization**
   - Use filters for date ranges
   - Paginate reports for large datasets
   - Consider caching for zone lookups

## 🐛 Testing Checklist

- [ ] Create multiple shifts
- [ ] Assign staff to shifts
- [ ] Record check-ins with tardiness
- [ ] Generate tardiness report
- [ ] Create work zones
- [ ] Authorize staff for zones
- [ ] Verify location in/out of zone
- [ ] Block unauthorized check-ins
- [ ] Generate unauthorized locations report
- [ ] Test overtime calculation
- [ ] Test absence marking
- [ ] Verify date range filtering

## 📝 Next Steps

1. Implement authentication in endpoints
2. Add frontend components for shift management
3. Add frontend components for geolocation verification
4. Integrate with existing payment calculation system
5. Add shift-based salary adjustments (overtime pay)
6. Add automated alerts for unauthorized locations
7. Add mobile app location services

---

**Version**: 1.0  
**Last Updated**: January 10, 2026
