# Testing Guide for Shifts & Geolocation Features

This guide will help you test the newly implemented features.

## Prerequisites

- Python backend running: `python app.py`
- Database initialized with new schema
- Postman or cURL for API testing
- A web browser or REST client

---

## 🧪 Testing Workflow

### Phase 1: Shift Management Testing

#### Test 1.1: Create Shifts
```bash
# Create Morning Shift
curl -X POST http://localhost:5000/api/shifts/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Morning Shift",
    "start_time": "08:00",
    "end_time": "17:00",
    "shift_type": "regular",
    "description": "Standard 9-hour day shift"
  }'

# Expected Response: 201 Created
# {
#   "success": true,
#   "message": "Shift created successfully",
#   "data": {
#     "id": 1,
#     "name": "Morning Shift",
#     ...
#   }
# }

# Create Night Shift
curl -X POST http://localhost:5000/api/shifts/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Night Shift",
    "start_time": "18:00",
    "end_time": "06:00",
    "shift_type": "night"
  }'
```

**Validation**:
- ✅ Response code is 201
- ✅ Shift ID is generated
- ✅ All fields returned in response

---

#### Test 1.2: Get All Shifts
```bash
curl http://localhost:5000/api/shifts/

# Expected: List of all shifts
```

**Validation**:
- ✅ Both shifts appear in list
- ✅ Shift times in correct format (HH:MM)

---

#### Test 1.3: Assign Shift to Staff
```bash
# Assume staff with ID 1 exists
curl -X POST http://localhost:5000/api/shifts/staff/1/assign \
  -H "Content-Type: application/json" \
  -d '{
    "shift_id": 1,
    "start_date": "2026-01-15",
    "end_date": "2026-12-31"
  }'

# Expected Response: 201 Created
```

**Validation**:
- ✅ Assignment successful
- ✅ Staff ID and Shift ID match request
- ✅ Dates saved correctly

---

#### Test 1.4: Get Current Shift
```bash
curl http://localhost:5000/api/shifts/staff/1/current

# Expected: Morning Shift (since 2026-01-15 is in range)
```

**Validation**:
- ✅ Returns active shift for today
- ✅ Shift details include start/end times

---

#### Test 1.5: Record Attendance with Tardiness
```bash
# Create attendance first (through existing API)
# Then record details

curl -X POST http://localhost:5000/api/shifts/attendance/1/details \
  -H "Content-Type: application/json" \
  -d '{
    "absence": false
  }'

# Expected: 201 Created with calculated fields
# {
#   "tardiness_minutes": 15,
#   "early_departure_minutes": 0,
#   "status": "late",
#   "overtime_hours": 0,
#   ...
# }
```

**Validation**:
- ✅ Tardiness calculated correctly
- ✅ Status set to "late" (if tardiness > 0)
- ✅ Work hours calculated

---

#### Test 1.6: Tardiness Report
```bash
curl "http://localhost:5000/api/shifts/report/tardiness?start_date=2026-01-15&end_date=2026-01-31"

# Expected: List of late arrivals
```

**Validation**:
- ✅ Shows staff who arrived late
- ✅ Displays tardiness in minutes
- ✅ Date filtering works

---

### Phase 2: Geolocation Testing

#### Test 2.1: Create Work Zones
```bash
# Create Main Office Zone
curl -X POST http://localhost:5000/api/geolocation/zones \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Main Office",
    "description": "Head office building",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "radius_meters": 100
  }'

# Expected: 201 Created

# Create Warehouse Zone
curl -X POST http://localhost:5000/api/geolocation/zones \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Warehouse",
    "description": "Goods warehouse",
    "latitude": 40.7200,
    "longitude": -74.0100,
    "radius_meters": 200
  }'
```

**Validation**:
- ✅ Both zones created
- ✅ Zone IDs generated
- ✅ Coordinates saved as decimal numbers

---

#### Test 2.2: Authorize Staff for Zone
```bash
curl -X POST http://localhost:5000/api/geolocation/staff/1/authorize-zone \
  -H "Content-Type: application/json" \
  -d '{
    "zone_id": 1
  }'

# Expected: 201 Created
```

**Validation**:
- ✅ Authorization created
- ✅ Staff can now use Main Office zone

---

#### Test 2.3: Get Authorized Zones for Staff
```bash
curl http://localhost:5000/api/geolocation/staff/1/authorized-zones

# Expected: List including Main Office
```

**Validation**:
- ✅ Returns authorized zones only
- ✅ Includes zone coordinates

---

#### Test 2.4: Verify Location (Within Zone)
```bash
# Test with coordinates INSIDE Main Office zone (40.7128, -74.0060)
curl -X POST http://localhost:5000/api/geolocation/verify-location/1 \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 40.7128,
    "longitude": -74.0060
  }'

# Expected: verified = true
# {
#   "verified": true,
#   "message": "Location verified",
#   "zones_check": [
#     {
#       "zone_name": "Main Office",
#       "distance_meters": 0,
#       "within_zone": true
#     }
#   ]
# }
```

**Validation**:
- ✅ `verified` is true
- ✅ `within_zone` is true for Main Office
- ✅ Distance is ~0 meters

---

#### Test 2.5: Verify Location (Outside Zone)
```bash
# Test with coordinates FAR AWAY from any zone (50.0, -100.0)
curl -X POST http://localhost:5000/api/geolocation/verify-location/1 \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 50.0,
    "longitude": -100.0
  }'

# Expected: verified = false
# {
#   "verified": false,
#   "message": "Not in any authorized zone",
#   "zones_check": [
#     {
#       "zone_name": "Main Office",
#       "distance_meters": 2345.67,
#       "within_zone": false
#     }
#   ]
# }
```

**Validation**:
- ✅ `verified` is false
- ✅ `within_zone` is false for all zones
- ✅ Distance calculated (should be thousands of meters)

---

#### Test 2.6: Record Geolocation Check
```bash
curl -X POST http://localhost:5000/api/geolocation/check \
  -H "Content-Type: application/json" \
  -d '{
    "attendance_id": 1,
    "staff_id": 1,
    "latitude": 40.7128,
    "longitude": -74.0060,
    "check_type": "check_in"
  }'

# Expected: 201 Created (within zone)
# or 403 Forbidden (outside zone)
```

**Validation**:
- ✅ Check recorded successfully
- ✅ is_within_zone field accurate
- ✅ Distance calculated

---

#### Test 2.7: Unauthorized Locations Report
```bash
curl "http://localhost:5000/api/geolocation/report/unauthorized-locations?start_date=2026-01-01&end_date=2026-01-31"

# Expected: List of violations
```

**Validation**:
- ✅ Shows only checks outside zones
- ✅ Includes staff name, date, coordinates

---

### Phase 3: Integration Testing

#### Test 3.1: Complete Clock-in Flow
```bash
# 1. Verify location is authorized
curl -X POST http://localhost:5000/api/geolocation/verify-location/1 \
  -H "Content-Type: application/json" \
  -d '{"latitude": 40.7128, "longitude": -74.0060}'

# 2. If verified=true, proceed with clock-in
# 3. Record geolocation check
curl -X POST http://localhost:5000/api/geolocation/check \
  -H "Content-Type: application/json" \
  -d '{
    "attendance_id": 1,
    "staff_id": 1,
    "latitude": 40.7128,
    "longitude": -74.0060,
    "check_type": "check_in"
  }'

# 4. Record attendance details
curl -X POST http://localhost:5000/api/shifts/attendance/1/details \
  -H "Content-Type: application/json" \
  -d '{"absence": false}'
```

**Validation**:
- ✅ All steps complete successfully
- ✅ Geolocation verified
- ✅ Attendance recorded with tardiness

---

#### Test 3.2: Complete Clock-out Flow
```bash
# Similar to clock-in but with check_type: "check_out"
curl -X POST http://localhost:5000/api/geolocation/check \
  -H "Content-Type: application/json" \
  -d '{
    "attendance_id": 1,
    "staff_id": 1,
    "latitude": 40.7128,
    "longitude": -74.0060,
    "check_type": "check_out"
  }'

# Then update attendance details
curl -X POST http://localhost:5000/api/shifts/attendance/1/details \
  -H "Content-Type: application/json" \
  -d '{"absence": false}'
```

**Validation**:
- ✅ Work hours calculated
- ✅ Overtime detected if applicable
- ✅ Status updated correctly

---

## 🔍 Edge Cases to Test

### Shift Edge Cases
- [ ] Assign shift with end_date = NULL (ongoing)
- [ ] Assign shift with start_date in the future
- [ ] Multiple shifts for same staff (different periods)
- [ ] Staff with no assigned shift
- [ ] Night shift spanning midnight (18:00 to 06:00)
- [ ] Record attendance for staff not assigned to shift

### Geolocation Edge Cases
- [ ] Staff with no authorized zones
- [ ] Staff authorized for multiple zones
- [ ] Location exactly at zone boundary (100m radius)
- [ ] Location slightly outside zone (101m radius)
- [ ] Very far location (different country)
- [ ] Zero radius zone
- [ ] Negative coordinates (southern/western hemisphere)

---

## 📊 Data Validation Checklist

### Shift Data
- [ ] Shift names are unique
- [ ] Start time < End time
- [ ] Date formats are YYYY-MM-DD
- [ ] Time formats are HH:MM
- [ ] Staff shift dates don't overlap for same shift
- [ ] Tardiness is >= 0
- [ ] Work hours calculated correctly

### Geolocation Data
- [ ] Zone names are unique
- [ ] Latitude is between -90 and 90
- [ ] Longitude is between -180 and 180
- [ ] Radius is positive integer
- [ ] Distance calculations are accurate
- [ ] Zone authorization is unique (staff, zone pair)
- [ ] Coordinates stored as decimal numbers

---

## 🐛 Error Case Testing

```bash
# Test missing required fields
curl -X POST http://localhost:5000/api/shifts/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Test"}'
# Expected: 400 Bad Request

# Test non-existent staff
curl http://localhost:5000/api/shifts/staff/99999/current
# Expected: 404 Not Found

# Test invalid date format
curl -X POST http://localhost:5000/api/shifts/staff/1/assign \
  -H "Content-Type: application/json" \
  -d '{
    "shift_id": 1,
    "start_date": "15-01-2026"
  }'
# Expected: 400 Bad Request

# Test duplicate zone name
curl -X POST http://localhost:5000/api/geolocation/zones \
  -H "Content-Type: application/json" \
  -d '{"name": "Main Office", "latitude": 0, "longitude": 0, "radius_meters": 100}'
# Expected: 400 Bad Request (zone already exists)
```

---

## 📝 Test Report Template

```
Test Date: __________
Tester: __________
Backend Version: 1.0

### Shift Tests
- [ ] Create shift: PASS / FAIL
- [ ] Get shifts: PASS / FAIL
- [ ] Assign shift: PASS / FAIL
- [ ] Get current shift: PASS / FAIL
- [ ] Tardiness calculation: PASS / FAIL
- [ ] Tardiness report: PASS / FAIL

### Geolocation Tests
- [ ] Create zone: PASS / FAIL
- [ ] Get zones: PASS / FAIL
- [ ] Authorize zone: PASS / FAIL
- [ ] Verify in zone: PASS / FAIL
- [ ] Verify out of zone: PASS / FAIL
- [ ] Record check: PASS / FAIL
- [ ] Unauthorized report: PASS / FAIL

### Issues Found:
1. 
2. 
3. 

### Overall Status: PASS / FAIL
```

---

## 🚀 Performance Testing

Monitor these metrics while testing:

```bash
# API Response Times
- List shifts: < 100ms
- Verify location: < 200ms (Haversine calculation)
- Get report: < 500ms
- Create zone: < 100ms

# Database
- Connections: < 20
- Queries per request: < 5
- Index usage: Confirm with EXPLAIN
```

---

## 📞 Common Issues & Solutions

### Issue: "No active shift found"
**Solution**: Ensure staff is assigned to a shift with start_date <= today

### Issue: "Location outside authorized zone"
**Solution**: Check zone radius and coordinates. Verify distance > radius

### Issue: "Zone already exists"
**Solution**: Zone names must be unique. Use PUT to update instead

### Issue: "Required fields missing"
**Solution**: Check request body has all required fields with correct format

---

**Last Updated**: January 10, 2026  
**Test Framework**: Manual (cURL/Postman)
