# API Quick Reference

## Base URL
```
http://localhost:5000/api
```

---

## 🕐 Shifts API

### Get All Shifts
```http
GET /shifts/
```
**Response**: List of all active shifts

### Create Shift
```http
POST /shifts/
Content-Type: application/json

{
  "name": "Morning Shift",
  "start_time": "08:00",
  "end_time": "17:00",
  "shift_type": "regular",  // regular, night, flexible
  "description": "Standard working shift"
}
```

### Get Staff Current Shift
```http
GET /shifts/staff/{staff_id}/current
```
**Returns**: Current active shift for staff member

### Assign Shift to Staff
```http
POST /shifts/staff/{staff_id}/assign
Content-Type: application/json

{
  "shift_id": 1,
  "start_date": "2026-01-15",
  "end_date": "2026-12-31"  // Optional
}
```

### Get Staff Shift History
```http
GET /shifts/staff/{staff_id}/history
```
**Returns**: All past and current shifts

### Record Attendance Details
```http
POST /shifts/attendance/{attendance_id}/details
Content-Type: application/json

{
  "absence": false  // Mark as absent if true
}
```
**Auto-calculates**: Tardiness, early departure, overtime, status

### Tardiness Report
```http
GET /shifts/report/tardiness?start_date=2026-01-01&end_date=2026-01-31
```
**Returns**: All late arrivals in period

### Overtime Report
```http
GET /shifts/report/overtime?start_date=2026-01-01&end_date=2026-01-31
```
**Returns**: All overtime hours recorded

---

## 📍 Geolocation API

### Get All Zones
```http
GET /geolocation/zones
```
**Response**: List of all active work zones

### Create Zone
```http
POST /geolocation/zones
Content-Type: application/json

{
  "name": "Main Office",
  "description": "Head office location",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "radius_meters": 100
}
```

### Get Zone Details
```http
GET /geolocation/zones/{zone_id}
```

### Update Zone
```http
PUT /geolocation/zones/{zone_id}
Content-Type: application/json

{
  "name": "Main Office Updated",
  "radius_meters": 150,
  "is_active": true
}
```

### Delete Zone
```http
DELETE /geolocation/zones/{zone_id}
```

### Get Staff Authorized Zones
```http
GET /geolocation/staff/{staff_id}/authorized-zones
```
**Returns**: All zones where staff is authorized

### Authorize Staff for Zone
```http
POST /geolocation/staff/{staff_id}/authorize-zone
Content-Type: application/json

{
  "zone_id": 1
}
```

### Verify Staff Location (Real-time)
```http
POST /geolocation/verify-location/{staff_id}
Content-Type: application/json

{
  "latitude": 40.7130,
  "longitude": -74.0061
}
```
**Response**:
```json
{
  "verified": true,
  "message": "Location verified",
  "zones_check": [
    {
      "zone_id": 1,
      "zone_name": "Main Office",
      "distance_meters": 25.5,
      "radius_meters": 100,
      "within_zone": true
    }
  ]
}
```

### Record Geolocation Check
```http
POST /geolocation/check
Content-Type: application/json

{
  "attendance_id": 123,
  "staff_id": 45,
  "latitude": 40.7130,
  "longitude": -74.0061,
  "check_type": "check_in"  // check_in, check_out, random_check
}
```
**Validates**: Location is within authorized zone

### Revoke Zone Authorization
```http
DELETE /geolocation/staff/{staff_id}/revoke-zone/{zone_id}
```

### Unauthorized Locations Report
```http
GET /geolocation/report/unauthorized-locations?start_date=2026-01-01&end_date=2026-01-31
```
**Returns**: All clock-ins outside authorized zones

### Zone Usage Report
```http
GET /geolocation/report/zone-usage?start_date=2026-01-01&end_date=2026-01-31
```
**Returns**: Zone usage statistics

---

## 📊 Response Format

All successful responses follow this format:
```json
{
  "success": true,
  "message": "Operation successful",
  "data": {}
}
```

Error responses:
```json
{
  "success": false,
  "error": "Error description"
}
```

---

## 🔍 Filtering

### Date Range Parameters
All report endpoints accept:
- `start_date` (required): YYYY-MM-DD format
- `end_date` (required): YYYY-MM-DD format

Example:
```http
GET /shifts/report/tardiness?start_date=2026-01-01&end_date=2026-01-31
```

---

## 📝 Data Types

### Time Format
```
HH:MM (24-hour format)
Example: "08:00", "17:30", "23:59"
```

### Date Format
```
YYYY-MM-DD
Example: "2026-01-15"
```

### DateTime Format
```
YYYY-MM-DD HH:MM:SS (UTC)
Example: "2026-01-15 08:30:45"
```

### Coordinates
```
latitude: -90 to +90 (decimal degrees)
longitude: -180 to +180 (decimal degrees)
Example: 40.7128, -74.0060
```

---

## 🧪 cURL Examples

### Create a Shift
```bash
curl -X POST http://localhost:5000/api/shifts/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Evening Shift",
    "start_time": "17:00",
    "end_time": "22:00",
    "shift_type": "regular"
  }'
```

### Verify Location
```bash
curl -X POST http://localhost:5000/api/geolocation/verify-location/1 \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 40.7128,
    "longitude": -74.0060
  }'
```

### Get Tardiness Report
```bash
curl "http://localhost:5000/api/shifts/report/tardiness?start_date=2026-01-01&end_date=2026-01-31"
```

### Create Work Zone
```bash
curl -X POST http://localhost:5000/api/geolocation/zones \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Warehouse",
    "latitude": 40.7000,
    "longitude": -74.0100,
    "radius_meters": 200
  }'
```

---

## 🔄 HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Success |
| 201 | Created - New resource created |
| 400 | Bad Request - Invalid data |
| 403 | Forbidden - Not authorized |
| 404 | Not Found - Resource doesn't exist |
| 500 | Server Error - Internal error |

---

## 🔐 Authentication (TODO)

Currently endpoints do not require authentication.  
Future implementation will use JWT tokens in header:
```http
Authorization: Bearer <token>
```

---

## 📞 Support

For issues or questions:
1. Check IMPLEMENTATION_GUIDE.md for detailed documentation
2. Review FEATURES_SUMMARY.md for feature overview
3. Check error messages in response body

---

**Last Updated**: January 10, 2026  
**API Version**: 1.0
