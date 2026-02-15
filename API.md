# API Documentation

## Base URL
- Development: `http://localhost:8000`
- Production: `https://api.yourapp.com`

## Authentication

All authenticated endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <token>
```

Obtain a token via the `/api/auth/login` endpoint.

---

## Endpoints

### Authentication

#### POST /api/auth/signup
Create a new user account.

**Request:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "securepassword"
}
```

**Response (201):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "is_admin": false,
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### POST /api/auth/login
Login and get JWT token.

**Request:**
```
username: string
password: string
```

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "is_active": true,
    "is_admin": false,
    "created_at": "2024-01-15T10:30:00Z"
  }
}
```

#### GET /api/auth/me
Get current user (requires auth).

**Response (200):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "is_admin": false,
  "created_at": "2024-01-15T10:30:00Z"
}
```

### Logs

#### POST /api/logs/ingest
Ingest a new log entry.

**Request:**
```json
{
  "service_name": "api-service",
  "level": "ERROR",
  "message": "Connection timeout: Failed to connect to database",
  "trace_id": "550e8400-e29b-41d4-a716-446655440000",
  "span_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
  "metadata": {
    "endpoint": "/api/users",
    "status_code": 500,
    "timeout_ms": 30000
  }
}
```

**Response (200):**
```json
{
  "id": 42,
  "service_name": "api-service",
  "level": "ERROR",
  "message": "Connection timeout...",
  "trace_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### GET /api/logs/
List logs with optional filtering.

**Query Parameters:**
- `service_name` (optional): Filter by service
- `level` (optional): Filter by level (ERROR, WARN, INFO, DEBUG)
- `limit` (default: 100, max: 1000): Results per page
- `offset` (default: 0): Pagination offset

**Response (200):**
```json
[
  {
    "id": 1,
    "service_name": "api-service",
    "level": "ERROR",
    "message": "...",
    "trace_id": "550e8400...",
    "timestamp": "2024-01-15T10:30:00Z"
  }
]
```

#### GET /api/logs/{id}
Get a single log entry.

**Response (200):** Same as log object above

#### GET /api/logs/{id}/analysis
Get AI analysis for a log.

**Response (200):**
```json
{
  "id": 1,
  "summary": "Database connection timeout",
  "root_cause": "PostgreSQL connection pool exhausted due to high concurrent requests",
  "suggested_fix": "Increase connection pool size or implement connection pooling middleware",
  "confidence_score": 0.92
}
```

#### GET /api/logs/stats/summary
Get log statistics.

**Query Parameters:**
- `hours` (default: 24): Time range in hours

**Response (200):**
```json
{
  "total_logs": 1250,
  "error_count": 45,
  "error_rate": 3.6,
  "services": 5,
  "time_range_hours": 24
}
```

### Chat

#### POST /api/chat/message
Send a message to AI and get a response.

**Request:**
```json
{
  "conversation_id": "conv-123456",
  "content": "Why did my API timeout?",
  "context_logs": [1, 2, 3]
}
```

**Response (200):**
```json
{
  "user_message_id": 1,
  "assistant_message_id": 2,
  "response": "Your API timeout was likely caused by...",
  "tokens": {
    "input": 150,
    "output": 250
  },
  "response_time_ms": 2345
}
```

#### GET /api/chat/conversations/{conversation_id}
Get chat history for a conversation.

**Response (200):**
```json
[
  {
    "id": 1,
    "conversation_id": "conv-123456",
    "role": "user",
    "content": "Why did my API timeout?",
    "timestamp": "2024-01-15T10:30:00Z"
  },
  {
    "id": 2,
    "conversation_id": "conv-123456",
    "role": "assistant",
    "content": "Your API timeout was likely...",
    "timestamp": "2024-01-15T10:31:00Z"
  }
]
```

#### POST /api/chat/feedback/{message_id}
Submit feedback on an AI response.

**Request:**
```json
{
  "feedback": "good",
  "user_rating": 5
}
```

**Response (200):**
```json
{
  "status": "feedback recorded"
}
```

### Metrics

#### POST /api/metrics/
Record a new metric.

**Request:**
```json
{
  "service_name": "api-service",
  "metric_type": "latency",
  "value": 245.5,
  "unit": "ms"
}
```

**Response (200):**
```json
{
  "id": 1,
  "service_name": "api-service",
  "metric_type": "latency",
  "value": 245.5,
  "unit": "ms",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### GET /api/metrics/
List metrics with optional filtering.

**Query Parameters:**
- `service_name` (optional)
- `metric_type` (optional): latency, error_rate, throughput
- `hours` (default: 24)

**Response (200):** Array of metric objects

#### GET /api/metrics/dashboard/overview
Get dashboard overview.

**Response (200):**
```json
{
  "error_rate": 3.6,
  "total_logs": 1250,
  "error_count": 45,
  "latency_ms": 245.5,
  "throughput_rps": 1200,
  "active_services": 5
}
```

#### GET /api/metrics/timeseries
Get time-series data for charting.

**Query Parameters:**
- `metric_type` (required): latency, error_rate, throughput
- `service_name` (optional)
- `hours` (default: 24)

**Response (200):**
```json
{
  "metric_type": "latency",
  "data": [
    {
      "timestamp": "2024-01-15T10:00:00Z",
      "value": 200,
      "service": "api-service"
    },
    {
      "timestamp": "2024-01-15T10:05:00Z",
      "value": 245,
      "service": "api-service"
    }
  ]
}
```

### Incidents

#### GET /api/incidents/
List incidents.

**Query Parameters:**
- `resolved` (default: false): Show resolved incidents
- `severity` (optional): low, medium, high, critical
- `hours` (default: 24)

**Response (200):**
```json
[
  {
    "id": 1,
    "service_name": "api-service",
    "incident_type": "error",
    "severity": "high",
    "description": "Database connection timeout",
    "detected_at": "2024-01-15T10:30:00Z",
    "resolved": false
  }
]
```

#### GET /api/incidents/stats/count
Get incident statistics.

**Query Parameters:**
- `hours` (default: 24)

**Response (200):**
```json
{
  "total_incidents": 5,
  "unresolved": 3,
  "critical": 1,
  "resolved_rate": 0.4
}
```

---

## Error Responses

All endpoints return appropriate HTTP status codes:

- `200` - OK
- `201` - Created
- `400` - Bad Request (validation error)
- `401` - Unauthorized (missing/invalid token)
- `404` - Not Found
- `500` - Internal Server Error

**Error Response Format:**
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Rate Limiting

Currently not enforced but the system is designed for easy addition:
- Plan: 100 requests/minute (standard tier)
- Returns `429` status when exceeded

---

## Pagination

List endpoints support pagination:

**Query Parameters:**
- `limit`: Results per page (default: 100, max: 1000)
- `offset`: Number of results to skip (default: 0)

---

## Example Usage

### cURL

```bash
# Get token
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user&password=pass"

# Ingest log
curl -X POST http://localhost:8000/api/logs/ingest \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "service_name": "api-service",
    "level": "ERROR",
    "message": "Connection timeout"
  }'
```

### Python

```python
import requests

API_URL = "http://localhost:8000"

# Login
resp = requests.post(f"{API_URL}/api/auth/login", data={
    "username": "user",
    "password": "pass"
})
token = resp.json()["access_token"]

# Ingest log
headers = {"Authorization": f"Bearer {token}"}
requests.post(f"{API_URL}/api/logs/ingest", 
    headers=headers,
    json={
        "service_name": "api-service",
        "level": "ERROR",
        "message": "Connection timeout"
    }
)
```

### JavaScript

```javascript
const API_URL = "http://localhost:8000";

// Login
const loginResp = await fetch(`${API_URL}/api/auth/login`, {
  method: "POST",
  body: new URLSearchParams({
    username: "user",
    password: "pass"
  })
});
const { access_token } = await loginResp.json();

// Ingest log
await fetch(`${API_URL}/api/logs/ingest`, {
  method: "POST",
  headers: {
    "Authorization": `Bearer ${access_token}`,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    service_name: "api-service",
    level: "ERROR",
    message: "Connection timeout"
  })
});
```

---

## Interactive API Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI where you can test all endpoints.
