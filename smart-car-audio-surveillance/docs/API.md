# API Documentation

## Base URL
- Development: `http://localhost:8000/api/v1`
- Production: `https://your-domain.com/api/v1`

## Authentication

All authenticated endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

### Obtain Token

**POST** `/auth/login`

Request Body:
```json
{
  "username": "string",
  "password": "string"
}
```

Response:
```json
{
  "access_token": "string",
  "refresh_token": "string",
  "token_type": "bearer"
}
```

### Register User

**POST** `/auth/register`

Request Body:
```json
{
  "email": "user@example.com",
  "username": "string",
  "password": "string",
  "full_name": "string",
  "phone": "string",
  "role": "car_owner"
}
```

## Smart Cars

### Get All Cars

**GET** `/cars`

Query Parameters:
- `skip` (int): Number of records to skip (pagination)
- `limit` (int): Maximum records to return

### Create Car

**POST** `/cars`

Request Body:
```json
{
  "vin": "1HGBH41JXMN109186",
  "make": "Tesla",
  "model": "Model 3",
  "year": 2023,
  "license_plate": "ABC123",
  "color": "White",
  "subscription_plan": "premium"
}
```

### Get Car by ID

**GET** `/cars/{car_id}`

### Update Car

**PUT** `/cars/{car_id}`

Request Body: (all fields optional)
```json
{
  "make": "Tesla",
  "model": "Model S",
  "is_active": true
}
```

### Delete Car

**DELETE** `/cars/{car_id}`

### Get Car Status

**GET** `/cars/{car_id}/status`

Response:
```json
{
  "car_id": 1,
  "is_connected": true,
  "last_connection": "2023-12-09T10:30:00",
  "device_count": 5,
  "online_devices": 4,
  "alerts_today": 2
}
```

## IOT Devices

### Get All Devices

**GET** `/devices`

### Create Device

**POST** `/devices`

Request Body:
```json
{
  "device_id": "DEV001",
  "device_name": "Front Audio Sensor",
  "device_type": "audio_sensor",
  "car_id": 1,
  "ip_address": "192.168.1.100",
  "mac_address": "00:1B:44:11:3A:B7",
  "location_description": "Front dashboard"
}
```

### Connect Device

**POST** `/devices/{device_id}/connect`

### Disconnect Device

**POST** `/devices/{device_id}/disconnect`

## Alerts

### Get All Alerts

**GET** `/alerts`

Query Parameters:
- `severity` (optional): Filter by severity (low, medium, high, critical)
- `skip` (int): Pagination offset
- `limit` (int): Maximum records

### Create Alert

**POST** `/alerts`

Request Body:
```json
{
  "car_id": 1,
  "alert_type": "collision",
  "severity": "critical",
  "title": "Collision Detected",
  "description": "Impact detected on front bumper",
  "confidence_score": 0.95,
  "latitude": 37.7749,
  "longitude": -122.4194
}
```

### Acknowledge Alert

**PUT** `/alerts/{alert_id}/acknowledge`

### Resolve Alert

**PUT** `/alerts/{alert_id}/resolve`

Request Body:
```json
{
  "resolution_notes": "False positive - speed bump"
}
```

### Get Alerts by Car

**GET** `/alerts/car/{car_id}`

### Get Alert Statistics

**GET** `/alerts/stats/summary`

Response:
```json
{
  "total_alerts": 150,
  "critical_alerts": 5,
  "unresolved_alerts": 12
}
```

## Audio Processing

### Upload Audio File

**POST** `/audio/upload`

Form Data:
- `file`: Audio file (wav, mp3, flac, m4a)
- `car_id`: Integer

Response:
```json
{
  "job_id": "job_1_1702123456",
  "status": "queued",
  "message": "Audio file uploaded successfully"
}
```

### Analyze Audio from URL

**POST** `/audio/analyze`

Request Body:
```json
{
  "audio_url": "https://s3.amazonaws.com/bucket/audio.wav",
  "car_id": 1
}
```

### Get Analysis Results

**GET** `/audio/results/{job_id}`

Response:
```json
{
  "job_id": "job_1_1702123456",
  "status": "completed",
  "results": {
    "detected_sounds": ["engine_noise", "tire_screech"],
    "confidence": 0.85,
    "alerts_generated": 1
  }
}
```

## Dashboard

### Get Dashboard Statistics

**GET** `/dashboard/stats`

Response:
```json
{
  "cars": {
    "total": 50,
    "active": 48,
    "connected": 45
  },
  "devices": {
    "total": 250,
    "online": 230
  },
  "alerts": {
    "total": 1500,
    "today": 12,
    "critical": 3
  }
}
```

### Get Recent Alerts

**GET** `/dashboard/alerts/recent`

Query Parameters:
- `limit` (int): Number of alerts to return (default: 10)

### Get Cars Status

**GET** `/dashboard/cars/status`

### Get Alerts Timeline

**GET** `/dashboard/alerts/timeline`

Query Parameters:
- `days` (int): Number of days to look back (default: 7)

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid input data",
  "message": "Validation error"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Insufficient permissions"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 429 Too Many Requests
```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

### 500 Internal Server Error
```json
{
  "message": "Internal server error",
  "detail": "An unexpected error occurred"
}
```

## Rate Limiting

- Default: 60 requests per minute per IP
- Burst: 10 requests
- Headers included in response:
  - `X-RateLimit-Limit`: Maximum requests allowed
  - `X-RateLimit-Remaining`: Remaining requests
  - `X-RateLimit-Reset`: Unix timestamp when limit resets

## User Roles & Permissions

### car_owner
- View/manage own cars
- View own alerts
- Upload audio files
- View own subscriptions

### iot_team
- Manage all IOT devices
- Connect/disconnect devices
- View device status
- Configure device settings

### service_staff
- View all cars and alerts
- Acknowledge/resolve alerts
- Access dashboard analytics
- Generate reports

### admin
- Full system access
- User management
- System configuration
- All CRUD operations
