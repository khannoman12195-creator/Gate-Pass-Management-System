# GPMS API Documentation

## Base URL
```
http://localhost:5000
```

---

## Authentication Endpoints

### 1. Login
**POST** `/login`

**Description**: Authenticate user and create session

**Request Body**:
```json
{
  "email": "admin@gpms.com",
  "password": "admin123",
  "remember": true
}
```

**Response**: 
- Success: Redirect to dashboard based on role
- Failure: Redirect to login with error message

**Status Codes**:
- `302`: Redirect (success or error)
- `400`: Invalid form data

---

### 2. Register
**POST** `/register`

**Description**: Create new user account

**Request Body**:
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "password123",
  "confirm_password": "password123",
  "full_name": "John Doe",
  "department_id": 1,
  "role": "employee"
}
```

**Response**: 
- Success: User created, redirect to login
- Failure: Form errors displayed

**Status Codes**:
- `302`: Redirect
- `400`: Validation error

---

### 3. Logout
**GET** `/logout`

**Description**: End user session

**Response**: Redirect to home page

**Status Codes**:
- `302`: Redirect

---

## Admin Endpoints

### 1. Admin Dashboard
**GET** `/admin/dashboard`

**Description**: Display admin dashboard with statistics

**Response**: HTML dashboard with:
- Stat cards (total, pending, approved, checked-in)
- 7-day activity chart
- Pass type distribution
- Recently approved passes
- Currently inside list

**Status Codes**:
- `200`: OK
- `403`: Forbidden (not admin)

---

### 2. Manage Passes
**GET** `/admin/passes`

**Query Parameters**:
```
status: pending|approved|rejected|checked_in|checked_out
type: visitor|employee|student|contractor
page: 1, 2, 3... (default: 1)
search: search term
```

**Response**: Paginated list of gate passes with details

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 3. Approve Pass
**POST** `/admin/approve/<pass_id>`

**Description**: Approve a pending gate pass

**Request Body**:
```json
{
  "approval_remarks": "Approved for office visit",
  "action": "approve"
}
```

**Response**: 
- Success: Pass status changed to 'approved', QR code generated
- Failure: Error message

**Status Codes**:
- `302`: Redirect
- `404`: Pass not found
- `403`: Forbidden

---

### 4. Reject Pass
**POST** `/admin/reject/<pass_id>`

**Description**: Reject a pending gate pass

**Request Body**:
```json
{
  "rejection_reason": "Visitor not authorized",
  "action": "reject"
}
```

**Response**: Pass status changed to 'rejected'

**Status Codes**:
- `302`: Redirect
- `404`: Pass not found
- `403`: Forbidden

---

### 5. Pass Details
**GET** `/admin/pass/<pass_id>`

**Description**: View detailed information about a pass

**Response**: Detailed pass view with QR code, user info, timeline

**Status Codes**:
- `200`: OK
- `404`: Pass not found
- `403`: Forbidden

---

### 6. Manage Security Staff
**GET** `/admin/security`

**Description**: List all security staff

**Query Parameters**:
```
page: 1, 2, 3... (default: 1)
search: search term
```

**Response**: Paginated list of security officers

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 7. Add Security Staff
**POST** `/admin/security/add`

**Description**: Create new security officer account

**Request Body**:
```json
{
  "username": "security02",
  "email": "security02@gpms.com",
  "password": "password123",
  "full_name": "Security Officer 2"
}
```

**Response**: New security user created

**Status Codes**:
- `302`: Redirect
- `400`: Validation error
- `403`: Forbidden

---

### 8. Delete Security Staff
**POST** `/admin/security/delete/<user_id>`

**Description**: Remove security officer account

**Response**: User deleted

**Status Codes**:
- `302`: Redirect
- `404`: User not found
- `403`: Forbidden

---

### 9. Manage Users
**GET** `/admin/users`

**Query Parameters**:
```
role: admin|security|employee|visitor|student (optional)
status: active|inactive (optional)
page: 1, 2, 3... (default: 1)
search: search term
```

**Response**: Paginated user list

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 10. Activate/Deactivate User
**POST** `/admin/user/<user_id>/toggle`

**Description**: Toggle user active status

**Response**: User status updated

**Status Codes**:
- `302`: Redirect
- `404`: User not found
- `403`: Forbidden

---

### 11. Manage Departments
**GET** `/admin/departments`

**Description**: List all departments

**Response**: Department list

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 12. Add Department
**POST** `/admin/department/add`

**Request Body**:
```json
{
  "name": "Marketing",
  "description": "Marketing Department"
}
```

**Response**: New department created

**Status Codes**:
- `302`: Redirect
- `400`: Validation error
- `403`: Forbidden

---

### 13. Daily Report
**GET** `/admin/report/daily`

**Query Parameters**:
```
date: YYYY-MM-DD (optional, defaults to today)
```

**Response**: Daily statistics, charts, pass breakdown

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 14. Monthly Report
**GET** `/admin/report/monthly`

**Query Parameters**:
```
month: 1-12 (optional, defaults to current)
year: YYYY (optional, defaults to current)
```

**Response**: Monthly statistics with daily breakdown

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 15. Export to CSV
**GET** `/admin/export/csv`

**Query Parameters**:
```
type: passes|users|security|logs
date_from: YYYY-MM-DD (optional)
date_to: YYYY-MM-DD (optional)
```

**Response**: CSV file download

**Status Codes**:
- `200`: OK (CSV file)
- `403`: Forbidden

---

### 16. Dashboard API (JSON)
**GET** `/admin/api/dashboard`

**Description**: Get dashboard data as JSON

**Response**:
```json
{
  "total_passes": 150,
  "pending_passes": 20,
  "approved_passes": 80,
  "checked_in": 35,
  "rejected": 15,
  "users_count": {
    "admin": 1,
    "security": 3,
    "employee": 45,
    "visitor": 50,
    "student": 200
  },
  "activity_7days": [...],
  "pass_distribution": {...}
}
```

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

## Security Endpoints

### 1. Security Dashboard
**GET** `/security/dashboard`

**Description**: Security officer dashboard

**Response**: HTML dashboard with stats and quick actions

**Status Codes**:
- `200`: OK
- `403`: Forbidden (not security)

---

### 2. Check-In (QR Scan)
**POST** `/security/check-in`

**Description**: Process QR code check-in

**Request Body**:
```json
{
  "qr_data": "PASS_ID|USER_NAME|PASS_TYPE|VISIT_DATE"
}
```

**Response**: 
- Success: Check-in recorded, status updated to 'checked_in'
- Failure: Error message

**Status Codes**:
- `200`: OK
- `400`: Invalid QR data
- `403`: Forbidden

---

### 3. Check-Out List
**GET** `/security/check-out`

**Query Parameters**:
```
page: 1, 2, 3... (default: 1)
search: search term
```

**Description**: List checked-in people for checkout

**Response**: Paginated list of currently inside people

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 4. Process Check-Out
**POST** `/security/check-out/<pass_id>`

**Description**: Mark pass as checked out

**Request Body**:
```json
{
  "remarks": "Left premises"
}
```

**Response**: Status changed to 'checked_out'

**Status Codes**:
- `302`: Redirect
- `404`: Pass not found
- `403`: Forbidden

---

### 5. Currently Inside Board
**GET** `/security/inside`

**Description**: Real-time board of who is currently inside

**Response**: Live list with duration calculations

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 6. Today's Logs
**GET** `/security/logs`

**Query Parameters**:
```
page: 1, 2, 3... (default: 1)
type: check_in|check_out|all (default: all)
```

**Description**: Activity logs for today

**Response**: Paginated activity log

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 7. QR Code Lookup (API)
**GET** `/security/api/qr/<qr_data>`

**Description**: Get pass info from QR code

**Response**:
```json
{
  "pass_id": 123,
  "user_name": "John Doe",
  "pass_type": "visitor",
  "visit_date": "2024-01-15",
  "status": "approved"
}
```

**Status Codes**:
- `200`: OK
- `404`: Pass not found
- `403`: Forbidden

---

### 8. Today's Stats (API)
**GET** `/security/api/stats`

**Description**: Today's statistics as JSON

**Response**:
```json
{
  "approved_today": 20,
  "checked_in_today": 15,
  "checked_out_today": 10,
  "currently_inside": 5
}
```

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

## User Endpoints

### 1. User Dashboard
**GET** `/user/dashboard`

**Description**: User dashboard with statistics

**Response**: HTML dashboard with personal stats

**Status Codes**:
- `200`: OK
- `403`: Forbidden (not user)

---

### 2. Request Gate Pass
**GET/POST** `/user/request-pass`

**Description**: Request new gate pass

**POST Request Body**:
```json
{
  "pass_type": "visitor",
  "purpose": "Meeting with manager",
  "visit_date": "2024-01-20",
  "visitor_name": "Jane Smith"
}
```

**Response**: 
- GET: Form page
- POST: Pass created, redirect to my_passes

**Status Codes**:
- `200`: OK
- `400`: Validation error
- `403`: Forbidden

---

### 3. My Passes
**GET** `/user/passes`

**Query Parameters**:
```
status: all|pending|approved|rejected|checked_in|checked_out
page: 1, 2, 3... (default: 1)
```

**Description**: User's gate passes

**Response**: Grid view of user's passes

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 4. View Pass Details
**GET** `/user/pass/<pass_id>`

**Description**: Detailed pass view with QR code

**Response**: Pass details, QR code, timeline, logs

**Status Codes**:
- `200`: OK
- `404`: Pass not found
- `403`: Forbidden

---

### 5. Download QR Code
**GET** `/user/pass/<pass_id>/qr`

**Description**: Download QR code as PNG

**Response**: PNG image file

**Status Codes**:
- `200`: OK (PNG file)
- `404`: Pass not found
- `403`: Forbidden

---

### 6. Cancel Pass
**POST** `/user/pass/<pass_id>/cancel`

**Description**: Cancel pending or approved pass

**Response**: Pass status changed to 'cancelled'

**Status Codes**:
- `302`: Redirect
- `404`: Pass not found
- `403`: Forbidden (can't cancel checked-in/out)

---

### 7. User Profile
**GET** `/user/profile`

**Description**: View user profile

**Response**: Profile information page

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 8. Edit Profile
**POST** `/user/profile/edit`

**Request Body**:
```json
{
  "full_name": "John Doe",
  "phone": "+1-555-0100",
  "change_password": false,
  "current_password": "password123",
  "new_password": "newpassword123"
}
```

**Response**: Profile updated

**Status Codes**:
- `302`: Redirect
- `400`: Validation error
- `403`: Forbidden

---

### 9. Pass History
**GET** `/user/history`

**Description**: Timeline of all user's gate passes

**Response**: History timeline view

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

### 10. User Statistics
**GET** `/user/statistics`

**Description**: Personal statistics and charts

**Response**: Statistics dashboard with charts

**Status Codes**:
- `200`: OK
- `403`: Forbidden

---

## Status Codes Reference

| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 302 | Redirect - Request redirected |
| 400 | Bad Request - Invalid input |
| 403 | Forbidden - Access denied |
| 404 | Not Found - Resource not found |
| 500 | Server Error - Internal error |

---

## Error Response Format

```json
{
  "error": "Error message",
  "code": 400,
  "details": "Additional details if available"
}
```

---

## Rate Limiting

Currently no rate limiting implemented. For production, consider:
- Max 100 requests per minute per IP
- Max 10 file uploads per day per user

---

## Authentication

All endpoints require:
- Valid user session (via Flask-Login)
- Appropriate user role
- CSRF token for POST requests (in forms)

---

## Data Formats

### Date Format
```
YYYY-MM-DD (e.g., 2024-01-15)
```

### DateTime Format
```
ISO 8601 (e.g., 2024-01-15T14:30:00)
```

### QR Code Data Format
```
PASS_ID|USER_NAME|PASS_TYPE|VISIT_DATE
Example: 123|John Doe|visitor|2024-01-15
```

---

## Example API Calls (cURL)

### Login
```bash
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=admin@gpms.com&password=admin123"
```

### Get Dashboard Data
```bash
curl -X GET http://localhost:5000/admin/api/dashboard \
  -H "Cookie: session=your_session_id"
```

### Request Gate Pass
```bash
curl -X POST http://localhost:5000/user/request-pass \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -H "Cookie: session=your_session_id" \
  -d "pass_type=visitor&purpose=Meeting&visit_date=2024-01-20&visitor_name=Jane"
```

---

## Testing the API

1. Login at `/login`
2. Use browser developer tools (F12) to inspect requests
3. Use Postman for API testing (import cURL commands)
4. Check console for errors and responses

---

*API Documentation - GPMS v1.0*
