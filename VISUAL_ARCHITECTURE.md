# Visual Architecture & Workflows

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      FRONTEND (React)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │   Shifts UI  │  │ Location UI  │  │  Reports UI  │           │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘           │
└─────────┼──────────────────┼──────────────────┼──────────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
        ┌────────────────────▼────────────────────┐
        │      FLASK API (Backend)                │
        │  ┌────────────────────────────────────┐ │
        │  │  /api/shifts/                      │ │
        │  │  /api/geolocation/                 │ │
        │  │  /api/attendance/                  │ │
        │  │  /api/staff/                       │ │
        │  └────────────────────────────────────┘ │
        └────────────────┬─────────────────────────┘
                         │
        ┌────────────────▼─────────────────────┐
        │   PostgreSQL Database                │
        │  ┌────────────────────────────────┐  │
        │  │ Shifts & Schedules             │  │
        │  │ - shifts                       │  │
        │  │ - staff_shifts                 │  │
        │  │ - attendance_details           │  │
        │  │                                │  │
        │  │ Geolocation                    │  │
        │  │ - geolocation_zones            │  │
        │  │ - authorized_zones             │  │
        │  │ - geolocation_checks           │  │
        │  └────────────────────────────────┘  │
        └────────────────────────────────────────┘
```

---

## 🔄 Shift Management Workflow

```
STAFF CLOCK-IN
    │
    ▼
GET CURRENT SHIFT
    │ (Query: staff_id, today's date)
    ▼
COMPARE CHECK-IN TIME WITH SHIFT START
    │
    ├─ ON TIME (≤ start_time)
    │   └─ Status: PRESENT
    │
    └─ LATE (> start_time)
        └─ Tardiness: Now - ShiftStart
            └─ Status: LATE
                │
                ▼
            RECORD ATTENDANCE DETAIL
            (shifts.py → AttendanceDetail model)
                │
                ▼
            AVAILABLE FOR REPORTING
            (tardiness_report, overtime_report)

STAFF CLOCK-OUT
    │
    ▼
CALCULATE WORK HOURS
    │ (CheckOut - CheckIn)
    ▼
GET SCHEDULED HOURS
    │ (ShiftEnd - ShiftStart)
    ▼
COMPARE WORK vs SCHEDULED
    │
    ├─ WORK < SCHEDULED
    │   └─ Early Departure: (Scheduled - Work)
    │
    └─ WORK > SCHEDULED
        └─ Overtime: (Work - Scheduled)
            └─ BOTH: Partial Attendance
```

---

## 🌍 Geolocation Verification Workflow

```
STAFF INITIATES CHECK-IN
    │
    ▼
GET DEVICE LOCATION (GPS)
    │ (latitude, longitude)
    ▼
GET AUTHORIZED ZONES FOR STAFF
    │ (Query: staff_id from authorized_zones)
    ▼
ITERATE THROUGH EACH ZONE
    │
    └─ For Each Zone:
        │
        ├─ CALCULATE DISTANCE
        │  │ (Haversine Formula)
        │  │ distance = R × atan2(√a, √(1-a))
        │  │
        │  ▼
        │  COMPARE WITH ZONE RADIUS
        │  │
        │  ├─ distance ≤ radius → WITHIN ZONE ✓
        │  │
        │  └─ distance > radius → OUTSIDE ZONE ✗
        │
        └─ STORE CLOSEST ZONE + DISTANCE

DECISION POINT
    │
    ├─ ANY ZONE MATCHED? → YES
    │   └─ LOCATION VERIFIED ✓
    │       └─ ALLOW CHECK-IN
    │
    └─ NO ZONES MATCHED
        └─ LOCATION NOT VERIFIED ✗
            └─ BLOCK CHECK-IN or WARN ADMIN

RECORD GEOLOCATION CHECK
    │ (geolocation_checks table)
    └─ Store: lat, lon, zone_id, distance, is_within_zone
```

---

## 📊 Data Model Relationships

```
┌─────────────────────────────────────────────────────────────┐
│                         STAFF                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ id, name, email, phone, daily_salary, etc.           │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
  │
  ├──────────────┬────────────────────────┬──────────────┐
  │              │                        │              │
  ▼              ▼                        ▼              ▼
SHIFTS      AUTHORIZED_ZONES      ATTENDANCE        GEOLOCATION
  │         (many:many)            (one:many)        CHECKS
  │                                   │              (one:many)
  ▼                                   ▼
STAFF_                          ATTENDANCE_
SHIFT                           DETAIL
(many:many)                      (one:one)
  │                                   │
  │                                   ▼
  │                            SHIFTS ◄─┘
  │                            (foreign key)
  │
  ▼
SHIFT
  │ (start_time, end_time, shift_type)
  │
  ├──────────────────┬──────────────────┐
  │                  │                  │
  ▼                  ▼                  ▼
ATTENDANCE    ATTENDANCE_       STAFF_
DETAILS       DETAIL           SHIFT
(1:N)         (extended)       (1:N)
```

---

## 📋 Database Table Structure

### Shifts Module
```
shifts
├─ id (PK)
├─ name (UNIQUE)
├─ start_time
├─ end_time
├─ shift_type
└─ is_active
     ▼
staff_shifts
├─ id (PK)
├─ staff_id (FK)
├─ shift_id (FK)
├─ start_date
├─ end_date
└─ is_active
     ▼
attendance_details
├─ id (PK)
├─ attendance_id (FK)
├─ shift_id (FK)
├─ tardiness_minutes
├─ early_departure_minutes
├─ status (enum)
├─ actual_work_hours
├─ overtime_hours
└─ is_verified
```

### Geolocation Module
```
geolocation_zones
├─ id (PK)
├─ name (UNIQUE)
├─ latitude
├─ longitude
├─ radius_meters
└─ is_active
     ▼
authorized_zones
├─ id (PK)
├─ staff_id (FK)
├─ zone_id (FK)
└─ is_authorized
     ▼
geolocation_checks
├─ id (PK)
├─ attendance_id (FK)
├─ staff_id (FK)
├─ latitude
├─ longitude
├─ zone_id (FK)
├─ distance_from_zone_meters
├─ is_within_zone
└─ check_type (enum)
```

---

## 🎯 API Response Flow

```
CLIENT REQUEST
    │
    ▼
FLASK ROUTE HANDLER
    │
    ├─ VALIDATE INPUT
    │  ├─ Check required fields
    │  ├─ Check format (date, time, coords)
    │  ├─ Check ranges (lat: -90~90, lon: -180~180)
    │  └─ Check for duplicates
    │
    ▼
PROCESS REQUEST
    │ (Database queries, calculations)
    │
    ├─ Load related data
    ├─ Perform calculations
    ├─ Create/Update records
    ├─ Calculate derived fields
    └─ Commit to database
    │
    ▼
FORMAT RESPONSE
    │
    ├─ Success (200, 201)
    │  ├─ success: true
    │  ├─ message: "Operation successful"
    │  └─ data: { ... }
    │
    └─ Error (400, 404, 500)
        ├─ success: false
        └─ error: "Error description"
        │
        ▼
    SEND TO CLIENT
        │
        ▼
    CLIENT PARSES JSON
```

---

## 🔐 Validation Pipeline

```
INPUT DATA
    │
    ▼
REQUIRED FIELDS CHECK
    ├─ All mandatory fields present?
    └─ YES → Continue | NO → 400 Bad Request
    │
    ▼
FORMAT VALIDATION
    ├─ Date format: YYYY-MM-DD?
    ├─ Time format: HH:MM?
    ├─ Coordinate format: decimal number?
    └─ YES → Continue | NO → 400 Bad Request
    │
    ▼
RANGE VALIDATION
    ├─ Latitude: -90 ≤ value ≤ 90?
    ├─ Longitude: -180 ≤ value ≤ 180?
    ├─ Radius: > 0?
    └─ YES → Continue | NO → 400 Bad Request
    │
    ▼
EXISTENCE VALIDATION
    ├─ Staff exists?
    ├─ Zone exists?
    ├─ Shift exists?
    └─ YES → Continue | NO → 404 Not Found
    │
    ▼
UNIQUENESS VALIDATION
    ├─ Shift name unique?
    ├─ Zone name unique?
    ├─ (Staff, Zone) pair unique?
    └─ YES → Continue | NO → 400 Conflict
    │
    ▼
APPROVED ✓
```

---

## 📈 Tardiness Calculation Algorithm

```
CHECK_IN_TIME: 08:15 AM
SHIFT_START: 08:00 AM

Step 1: Convert to minutes
    08:15 = 8 × 60 + 15 = 495 minutes
    08:00 = 8 × 60 + 0 = 480 minutes

Step 2: Calculate difference
    Tardiness = 495 - 480 = 15 minutes

Step 3: Determine status
    IF tardiness > 0:
        status = "late"
    ELSE:
        status = "present"

Result:
    tardiness_minutes = 15
    status = "late"
```

---

## 📍 Geolocation Distance Calculation

```
HAVERSINE FORMULA

Input:
    (lat1, lon1) = Staff location (40.7128, -74.0060)
    (lat2, lon2) = Zone center (40.7150, -74.0080)
    R = Earth radius = 6,371,000 meters

Step 1: Convert to radians
    lat1_rad = 40.7128° × π/180
    lon1_rad = -74.0060° × π/180
    (same for lat2, lon2)

Step 2: Calculate differences
    Δlat = lat2_rad - lat1_rad
    Δlon = lon2_rad - lon1_rad

Step 3: Apply Haversine formula
    a = sin²(Δlat/2) + cos(lat1_rad) × cos(lat2_rad) × sin²(Δlon/2)
    c = 2 × atan2(√a, √(1-a))
    distance = R × c

Step 4: Compare with radius
    IF distance ≤ radius (100m):
        is_within_zone = TRUE
    ELSE:
        is_within_zone = FALSE

Example Result:
    distance = 32.5 meters
    radius = 100 meters
    is_within_zone = TRUE ✓
```

---

## 🔗 API Integration Points

```
EXISTING SYSTEM          NEW FEATURES
┌──────────────────┐    ┌──────────────────┐
│ Staff            │    │ Shifts           │
│ Attendance       │───▶│ Shift Details    │
│ Face Recognition │    │                  │
│ Payments         │    │ Geolocation      │
└──────────────────┘    │ Zone Checks      │
                        └──────────────────┘
                             │
                             ▼
                        ┌──────────────────┐
                        │ Reports          │
                        │ - Tardiness      │
                        │ - Overtime       │
                        │ - Violations     │
                        │ - Zone Usage     │
                        └──────────────────┘
```

---

## 📞 Performance Metrics

```
Expected API Response Times:

GET /api/shifts/
    - Query: All shifts
    - Expected: < 100ms

GET /api/shifts/staff/{id}/current
    - Query: Current shift for staff
    - Expected: < 50ms
    - Indexed on: (staff_id, start_date)

POST /api/geolocation/verify-location/{id}
    - Calculation: Haversine × N zones
    - Expected: < 200ms (5 zones)
    - CPU bound, not I/O

GET /api/shifts/report/tardiness?start_date=...&end_date=...
    - Query: Date range query
    - Expected: < 500ms (large dataset)
    - Indexed on: attendance(staff_id, date)

Database Metrics:
    - Connections: < 20
    - Queries per request: < 5
    - Index usage: Verified with EXPLAIN
    - Transaction time: < 100ms
```

---

## 🎓 Example: Complete Clock-In Flow

```
TIME: 08:15 AM
LOCATION: 40.7128, -74.0060

1. FRONTEND
   get_location()
   → lat: 40.7128, lon: -74.0060
   │
   ▼

2. VERIFY LOCATION
   POST /api/geolocation/verify-location/1
   → Response:
     {
       "verified": true,
       "distance_meters": 32.5,
       "zones_check": [
         {
           "zone_name": "Main Office",
           "within_zone": true
         }
       ]
     }
   │
   ├─ if verified = false → ALERT USER and STOP
   │
   ▼

3. CREATE ATTENDANCE RECORD
   (existing attendance API)
   → attendance_id: 123
   │
   ▼

4. RECORD GEOLOCATION CHECK
   POST /api/geolocation/check
   {
     "attendance_id": 123,
     "staff_id": 1,
     "latitude": 40.7128,
     "longitude": -74.0060,
     "check_type": "check_in"
   }
   → Creates geolocation_checks record
   │
   ▼

5. RECORD ATTENDANCE DETAILS
   POST /api/shifts/attendance/123/details
   {
     "absence": false
   }
   → Calculates:
     - tardiness_minutes: 15
     - status: "late"
     - actual_work_hours: will_be_calculated_at_checkout
   │
   ▼

6. DISPLAY TO USER
   ✓ Check-in successful
   ⚠ You are 15 minutes late
   📍 Location: Main Office
   🕐 Shift: Morning (08:00-17:00)
```

---

**Last Updated**: January 10, 2026
