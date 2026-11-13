# Phase 2 API Quick Reference

## Professor Types

### List All Types
```http
GET /api/v1/professor-types
```

### Create Type
```http
POST /api/v1/professor-types
Content-Type: application/json

{
  "name": "Professeur Assistant",
  "max_hours": 10,
  "tp_hours_weight": 1.0,
  "cours_hours_weight": 1.0,
  "td_hours_weight": 1.5,
  "hourly_cost": 150.0,
  "is_vacataire": true,
  "description": "Part-time assistant professor",
  "created_by_admin_id": 1
}
```

### Get Type
```http
GET /api/v1/professor-types/1
```

### Update Type
```http
PUT /api/v1/professor-types/1
Content-Type: application/json

{
  "max_hours": 12,
  "hourly_cost": 175.0
}
```

### Delete Type
```http
DELETE /api/v1/professor-types/1
```

---

## Professors

### List All Professors
```http
GET /api/v1/professors
```

### Create Professor
```http
POST /api/v1/professors
Content-Type: application/json

{
  "first_name": "Ahmed",
  "last_name": "Benali",
  "email": "a.benali@university.ma",
  "grade": "Professeur Assistant",
  "office": "Building B, Room 305",
  "hiring_date": "2023-09-01",
  "professor_type_id": 1,
  "created_by_admin_id": 1,
  "send_welcome_email": false
}
```

### Get Professor
```http
GET /api/v1/professors/1
```

### Update Professor
```http
PUT /api/v1/professors/1
Content-Type: application/json

{
  "name": "Ahmed Benali",
  "grade": "Professeur Adjoint",
  "office": "Building A, Room 201"
}
```

### Get Workload
```http
GET /api/v1/professors/1/workload
```

### Delete Professor
```http
DELETE /api/v1/professors/1
```

---

## Availability

### Get Professor Availabilities
```http
GET /api/v1/professors/1/availabilities
```

### Create Weekly Availability
```http
POST /api/v1/availabilities
Content-Type: application/json

{
  "professor_id": 1,
  "day_of_week": "Monday",
  "start_time": "08:00",
  "end_time": "16:00",
  "is_available": true
}
```

### Create Specific Date Unavailability
```http
POST /api/v1/availabilities
Content-Type: application/json

{
  "professor_id": 1,
  "specific_date": "2025-12-25",
  "is_available": false,
  "reason": "Christmas Holiday"
}
```

### Create Date Range Unavailability
```http
POST /api/v1/availabilities
Content-Type: application/json

{
  "professor_id": 1,
  "start_date": "2025-12-20",
  "end_date": "2025-12-22",
  "is_available": false,
  "reason": "Conference"
}
```

### Set Weekly Schedule (All Days at Once)
```http
POST /api/v1/professors/1/weekly-schedule
Content-Type: application/json

{
  "schedule": {
    "Monday": {
      "start_time": "08:00",
      "end_time": "16:00",
      "is_available": true
    },
    "Tuesday": {
      "start_time": "08:00",
      "end_time": "12:00",
      "is_available": true
    },
    "Wednesday": {
      "is_available": false,
      "reason": "Research day"
    },
    "Thursday": {
      "start_time": "14:00",
      "end_time": "18:00",
      "is_available": true
    },
    "Friday": {
      "start_time": "08:00",
      "end_time": "16:00",
      "is_available": true
    }
  }
}
```

### Update Availability
```http
PUT /api/v1/availabilities/1
Content-Type: application/json

{
  "start_time": "09:00",
  "end_time": "17:00",
  "reason": "Updated schedule"
}
```

### Delete Availability
```http
DELETE /api/v1/availabilities/1
```

---

## Response Examples

### Professor Type Response
```json
{
  "id": 1,
  "name": "Professeur Assistant",
  "max_hours": 10,
  "tp_hours_weight": 1.0,
  "cours_hours_weight": 1.0,
  "td_hours_weight": 1.5,
  "hourly_cost": 150.0,
  "is_vacataire": true,
  "description": "Part-time assistant professor",
  "created_at": "2025-12-13T10:00:00",
  "updated_at": "2025-12-13T10:00:00"
}
```

### Professor Response
```json
{
  "id": 1,
  "user_id": 5,
  "name": "Ahmed Benali",
  "email": "a.benali@university.ma",
  "grade": "Professeur Assistant",
  "office": "Building B, Room 305",
  "hiring_date": "2023-09-01",
  "total_hours_assigned": 0.0,
  "professor_type": {
    "id": 1,
    "name": "Professeur Assistant",
    "max_hours": 10,
    "is_vacataire": true,
    "hourly_cost": 150.0
  },
  "created_at": "2025-12-13T10:00:00"
}
```

### Workload Response
```json
{
  "professor_id": 1,
  "professor_name": "Ahmed Benali",
  "professor_type": "Professeur Assistant",
  "max_hours": 10,
  "breakdown": {
    "cours_hours": 4,
    "cours_weighted": 4.0,
    "td_hours": 3,
    "td_weighted": 4.5,
    "tp_hours": 2,
    "tp_weighted": 2.0
  },
  "total_actual_hours": 9,
  "total_weighted_hours": 10.5,
  "remaining_hours": -0.5,
  "utilization_percentage": 105.0,
  "is_overloaded": true,
  "total_cost": 1575.0,
  "assignments_count": 3
}
```

### Availabilities Response
```json
{
  "professor_id": 1,
  "professor_name": "Ahmed Benali",
  "recurring_weekly": [
    {
      "id": 1,
      "day_of_week": "Monday",
      "start_time": "08:00",
      "end_time": "16:00",
      "is_available": true,
      "reason": null
    }
  ],
  "specific_dates": [
    {
      "id": 10,
      "specific_date": "2025-12-15",
      "is_available": false,
      "reason": "Conference"
    }
  ]
}
```

---

## Common Status Codes

- `200 OK` - Success
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid input
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

---

## Testing

```bash
# Run all Phase 2 tests
python test_phase2.py

# Or test individual endpoints with curl
curl http://localhost:5000/api/v1/professor-types
curl http://localhost:5000/api/v1/professors
curl http://localhost:5000/api/v1/professors/1/workload
```
