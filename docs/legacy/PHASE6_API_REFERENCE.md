# Phase 6: Event Management - API Reference

Complete API documentation for Phase 6 Event Management endpoints.

## Table of Contents

1. [Event Management Endpoints](#event-management-endpoints)
2. [Event Schedule Management Endpoints](#event-schedule-management-endpoints)
3. [Data Models](#data-models)
4. [Error Responses](#error-responses)

---

## Event Management Endpoints

### 1. List All Events

**Endpoint:** `GET /api/admin/events`

**Description:** Retrieve all events with optional filtering

**Authentication:** Required (Admin)

**Query Parameters:**
- `status` (optional): Filter by status (pending, scheduled, completed, cancelled)
- `event_type` (optional): Filter by event type
- `academic_session_id` (optional): Filter by academic session

**Response:**
```json
{
  "events": [
    {
      "id": 1,
      "title": "Final Exam - Database Systems",
      "event_type": "exam",
      "description": "Comprehensive final exam",
      "module_element_id": 5,
      "module_element": {
        "id": 5,
        "name": "Database Systems",
        "module": {
          "id": 2,
          "name": "Computer Science Core"
        }
      },
      "academic_session_id": 1,
      "academic_session": {
        "id": 1,
        "name": "2023-2024",
        "is_current": true
      },
      "participant_type": "students",
      "status": "scheduled",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

---

### 2. Create Event

**Endpoint:** `POST /api/admin/events`

**Description:** Create a new event

**Authentication:** Required (Admin)

**Request Body:**
```json
{
  "title": "Final Exam - Database Systems",
  "event_type": "exam",
  "description": "Comprehensive final exam covering all course material",
  "module_element_id": 5,
  "academic_session_id": 1,
  "participant_type": "students",
  "status": "pending"
}
```

**Required Fields:**
- `title`: String (max 200 characters)
- `event_type`: Enum (exam, tp_session, conference, workshop, ceremony)

**Optional Fields:**
- `description`: String (text)
- `module_element_id`: Integer (required for exam and tp_session types)
- `academic_session_id`: Integer
- `participant_type`: Enum (students, professors, all, external) - defaults to 'students'
- `status`: Enum (pending, scheduled, completed, cancelled) - defaults to 'pending'

**Validation Rules:**
- `module_element_id` is required when `event_type` is 'exam' or 'tp_session'
- `module_element_id` must reference an existing module element
- `academic_session_id` must reference an existing academic session

**Response (Success - 201):**
```json
{
  "message": "Event created successfully",
  "event": {
    "id": 1,
    "title": "Final Exam - Database Systems",
    "event_type": "exam",
    "status": "pending"
  }
}
```

**Response (Error - 400):**
```json
{
  "error": "Module element is required for exam events"
}
```

---

### 3. Get Event Details

**Endpoint:** `GET /api/admin/events/{id}`

**Description:** Retrieve detailed information about a specific event

**Authentication:** Required (Admin)

**Path Parameters:**
- `id`: Event ID (integer)

**Response:**
```json
{
  "event": {
    "id": 1,
    "title": "Final Exam - Database Systems",
    "event_type": "exam",
    "description": "Comprehensive final exam",
    "module_element_id": 5,
    "module_element": {
      "id": 5,
      "name": "Database Systems",
      "element_type": "lecture",
      "module": {
        "id": 2,
        "name": "Computer Science Core"
      }
    },
    "academic_session_id": 1,
    "academic_session": {
      "id": 1,
      "name": "2023-2024",
      "start_date": "2023-09-01",
      "end_date": "2024-06-30",
      "is_current": true
    },
    "participant_type": "students",
    "status": "scheduled",
    "schedules": [
      {
        "id": 1,
        "event_date": "2024-06-15",
        "start_time": "14:00:00",
        "end_time": "16:00:00",
        "classroom": {
          "id": 3,
          "name": "Amphitheater A",
          "capacity": 100
        },
        "supervisor": {
          "id": 2,
          "first_name": "John",
          "last_name": "Smith"
        },
        "capacity_needed": 50,
        "registered_count": 48,
        "status": "scheduled"
      }
    ],
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

---

### 4. Update Event

**Endpoint:** `PUT /api/admin/events/{id}`

**Description:** Update an existing event

**Authentication:** Required (Admin)

**Path Parameters:**
- `id`: Event ID (integer)

**Request Body:**
```json
{
  "title": "Final Exam - Advanced Database Systems",
  "description": "Updated exam description",
  "status": "scheduled"
}
```

**Updatable Fields:**
- `title`
- `description`
- `module_element_id`
- `academic_session_id`
- `participant_type`
- `status`

**Note:** Cannot change `event_type` after creation

**Response:**
```json
{
  "message": "Event updated successfully",
  "event": {
    "id": 1,
    "title": "Final Exam - Advanced Database Systems",
    "status": "scheduled"
  }
}
```

---

### 5. Delete Event

**Endpoint:** `DELETE /api/admin/events/{id}`

**Description:** Delete an event and all its schedules

**Authentication:** Required (Admin)

**Path Parameters:**
- `id`: Event ID (integer)

**Response:**
```json
{
  "message": "Event and all associated schedules deleted successfully"
}
```

**Note:** This operation cascades to delete all event schedules

---

### 6. Get Events by Type

**Endpoint:** `GET /api/admin/events/type/{type}`

**Description:** Retrieve all events of a specific type

**Authentication:** Required (Admin)

**Path Parameters:**
- `type`: Event type (exam, tp_session, conference, workshop, ceremony)

**Response:**
```json
{
  "event_type": "exam",
  "events": [
    {
      "id": 1,
      "title": "Final Exam - Database Systems",
      "module_element": {
        "id": 5,
        "name": "Database Systems"
      },
      "status": "scheduled"
    }
  ]
}
```

---

### 7. Get Events by Academic Session

**Endpoint:** `GET /api/admin/events/session/{session_id}`

**Description:** Retrieve all events for a specific academic session

**Authentication:** Required (Admin)

**Path Parameters:**
- `session_id`: Academic session ID (integer)

**Response:**
```json
{
  "academic_session": {
    "id": 1,
    "name": "2023-2024"
  },
  "events": [
    {
      "id": 1,
      "title": "Final Exam - Database Systems",
      "event_type": "exam",
      "status": "scheduled"
    }
  ]
}
```

---

### 8. Get Upcoming Events

**Endpoint:** `GET /api/admin/events/upcoming`

**Description:** Retrieve events with upcoming schedules

**Authentication:** Required (Admin)

**Query Parameters:**
- `days` (optional): Number of days to look ahead (default: 30)

**Response:**
```json
{
  "upcoming_events": [
    {
      "id": 2,
      "title": "TP: Web Development - REST APIs",
      "event_type": "tp_session",
      "next_schedule": {
        "event_date": "2024-03-10",
        "start_time": "08:00:00",
        "classroom": "Lab A"
      },
      "days_until": 5
    }
  ]
}
```

---

## Event Schedule Management Endpoints

### 1. List All Event Schedules

**Endpoint:** `GET /api/admin/event-schedules`

**Description:** Retrieve all event schedules with optional filtering

**Authentication:** Required (Admin)

**Query Parameters:**
- `status` (optional): Filter by status
- `event_id` (optional): Filter by event
- `classroom_id` (optional): Filter by classroom
- `date_from` (optional): Filter schedules from date (YYYY-MM-DD)
- `date_to` (optional): Filter schedules to date (YYYY-MM-DD)

**Response:**
```json
{
  "schedules": [
    {
      "id": 1,
      "event_id": 1,
      "event": {
        "id": 1,
        "title": "Final Exam - Database Systems",
        "event_type": "exam"
      },
      "event_date": "2024-06-15",
      "start_time": "14:00:00",
      "end_time": "16:00:00",
      "classroom_id": 3,
      "classroom": {
        "id": 3,
        "name": "Amphitheater A",
        "capacity": 100
      },
      "supervisor_id": 2,
      "supervisor": {
        "id": 2,
        "first_name": "John",
        "last_name": "Smith",
        "email": "john.smith@university.edu"
      },
      "capacity_needed": 50,
      "registered_count": 48,
      "blocks_regular_schedule": true,
      "status": "scheduled",
      "notes": "Bring ID cards",
      "created_at": "2024-01-15T10:00:00Z",
      "updated_at": "2024-01-15T10:00:00Z"
    }
  ]
}
```

---

### 2. Create Event Schedule

**Endpoint:** `POST /api/admin/event-schedules`

**Description:** Create a new event schedule with automatic conflict checking

**Authentication:** Required (Admin)

**Request Body:**
```json
{
  "event_id": 1,
  "event_date": "2024-06-15",
  "start_time": "14:00:00",
  "end_time": "16:00:00",
  "classroom_id": 3,
  "supervisor_id": 2,
  "capacity_needed": 50,
  "blocks_regular_schedule": true,
  "notes": "Students must bring ID cards"
}
```

**Required Fields:**
- `event_id`: Integer
- `event_date`: Date (YYYY-MM-DD)
- `start_time`: Time (HH:MM:SS)
- `end_time`: Time (HH:MM:SS)

**Optional Fields:**
- `classroom_id`: Integer
- `supervisor_id`: Integer
- `capacity_needed`: Integer
- `registered_count`: Integer (defaults to 0)
- `blocks_regular_schedule`: Boolean (defaults to true)
- `status`: Enum (scheduled, completed, cancelled) - defaults to 'scheduled'
- `notes`: String (text)

**Validation Rules:**
- `event_id` must reference an existing event
- `end_time` must be after `start_time`
- If `classroom_id` provided, classroom capacity must be ≥ `capacity_needed`
- Automatic conflict detection for classroom and supervisor
- Sends notifications to supervisor and participants

**Response (Success - 201):**
```json
{
  "message": "Event schedule created successfully. Notifications sent to 48 participants and supervisor.",
  "schedule": {
    "id": 1,
    "event_date": "2024-06-15",
    "start_time": "14:00:00",
    "end_time": "16:00:00",
    "status": "scheduled"
  },
  "notifications_sent": 49
}
```

**Response (Error - 400 - Capacity):**
```json
{
  "error": "Classroom capacity (35) is less than required capacity (50)"
}
```

**Response (Warning - 200 - Conflicts):**
```json
{
  "warning": "Schedule created with conflicts",
  "schedule": {
    "id": 1,
    "event_date": "2024-06-15"
  },
  "conflicts": {
    "classroom": [
      {
        "type": "event_schedule",
        "event_title": "Workshop: Git Basics",
        "time": "14:00 - 16:00"
      }
    ],
    "supervisor": []
  }
}
```

---

### 3. Get Event Schedule Details

**Endpoint:** `GET /api/admin/event-schedules/{id}`

**Description:** Retrieve detailed information about a specific event schedule

**Authentication:** Required (Admin)

**Path Parameters:**
- `id`: Event schedule ID (integer)

**Response:**
```json
{
  "schedule": {
    "id": 1,
    "event_id": 1,
    "event": {
      "id": 1,
      "title": "Final Exam - Database Systems",
      "event_type": "exam",
      "description": "Comprehensive final exam"
    },
    "event_date": "2024-06-15",
    "start_time": "14:00:00",
    "end_time": "16:00:00",
    "classroom_id": 3,
    "classroom": {
      "id": 3,
      "name": "Amphitheater A",
      "building": "Main Building",
      "capacity": 100,
      "equipment": ["Projector", "Audio System"]
    },
    "supervisor_id": 2,
    "supervisor": {
      "id": 2,
      "first_name": "John",
      "last_name": "Smith",
      "email": "john.smith@university.edu",
      "phone": "+1234567890"
    },
    "capacity_needed": 50,
    "registered_count": 48,
    "blocks_regular_schedule": true,
    "status": "scheduled",
    "notes": "Students must bring ID cards",
    "created_at": "2024-01-15T10:00:00Z",
    "updated_at": "2024-01-15T10:00:00Z"
  }
}
```

---

### 4. Update Event Schedule

**Endpoint:** `PUT /api/admin/event-schedules/{id}`

**Description:** Update an existing event schedule

**Authentication:** Required (Admin)

**Path Parameters:**
- `id`: Event schedule ID (integer)

**Request Body:**
```json
{
  "start_time": "15:00:00",
  "end_time": "17:00:00",
  "notes": "Time changed due to room conflict",
  "status": "scheduled"
}
```

**Updatable Fields:**
- `event_date`
- `start_time`
- `end_time`
- `classroom_id`
- `supervisor_id`
- `capacity_needed`
- `registered_count`
- `blocks_regular_schedule`
- `status`
- `notes`

**Response:**
```json
{
  "message": "Event schedule updated successfully",
  "schedule": {
    "id": 1,
    "event_date": "2024-06-15",
    "start_time": "15:00:00",
    "end_time": "17:00:00"
  }
}
```

---

### 5. Delete Event Schedule

**Endpoint:** `DELETE /api/admin/event-schedules/{id}`

**Description:** Delete an event schedule

**Authentication:** Required (Admin)

**Path Parameters:**
- `id`: Event schedule ID (integer)

**Response:**
```json
{
  "message": "Event schedule deleted successfully"
}
```

---

### 6. Check Scheduling Conflicts

**Endpoint:** `POST /api/admin/event-schedules/check-conflicts`

**Description:** Check for scheduling conflicts before creating a schedule

**Authentication:** Required (Admin)

**Request Body:**
```json
{
  "event_date": "2024-03-10",
  "start_time": "08:00:00",
  "end_time": "10:00:00",
  "classroom_id": 5,
  "supervisor_id": 3,
  "exclude_schedule_id": null
}
```

**Required Fields:**
- `event_date`: Date (YYYY-MM-DD)
- `start_time`: Time (HH:MM:SS)
- `end_time`: Time (HH:MM:SS)

**Optional Fields:**
- `classroom_id`: Integer (if provided, checks classroom conflicts)
- `supervisor_id`: Integer (if provided, checks supervisor conflicts)
- `exclude_schedule_id`: Integer (exclude this schedule from conflict check, useful for updates)

**Response (No Conflicts):**
```json
{
  "has_conflicts": false,
  "conflicts": {
    "classroom": [],
    "supervisor": []
  }
}
```

**Response (With Conflicts):**
```json
{
  "has_conflicts": true,
  "conflicts": {
    "classroom": [
      {
        "type": "event_schedule",
        "event_title": "TP: Machine Learning",
        "event_type": "tp_session",
        "time": "08:00 - 10:00",
        "details": "Another event is scheduled in this classroom during this time"
      },
      {
        "type": "regular_schedule",
        "course": "Advanced Algorithms - Lecture",
        "time": "08:00 - 10:00",
        "details": "Regular class scheduled in this classroom"
      }
    ],
    "supervisor": [
      {
        "type": "regular_schedule",
        "course": "Data Structures - TP",
        "time": "08:00 - 10:00",
        "details": "Professor has a regular teaching assignment"
      }
    ]
  }
}
```

---

### 7. Get Event Schedules by Event

**Endpoint:** `GET /api/admin/event-schedules/event/{event_id}`

**Description:** Retrieve all schedules for a specific event

**Authentication:** Required (Admin)

**Path Parameters:**
- `event_id`: Event ID (integer)

**Response:**
```json
{
  "event": {
    "id": 2,
    "title": "TP: Web Development - REST APIs",
    "event_type": "tp_session"
  },
  "schedules": [
    {
      "id": 2,
      "event_date": "2024-03-10",
      "start_time": "08:00:00",
      "end_time": "10:00:00",
      "classroom": {
        "id": 5,
        "name": "Lab A"
      },
      "supervisor": {
        "id": 3,
        "name": "Prof. John Smith"
      },
      "status": "scheduled"
    },
    {
      "id": 3,
      "event_date": "2024-03-17",
      "start_time": "08:00:00",
      "end_time": "10:00:00",
      "classroom": {
        "id": 5,
        "name": "Lab A"
      },
      "supervisor": {
        "id": 3,
        "name": "Prof. John Smith"
      },
      "status": "scheduled"
    }
  ]
}
```

---

## Data Models

### Event Model

```python
{
  "id": Integer,
  "title": String(200),
  "event_type": Enum('exam', 'tp_session', 'conference', 'workshop', 'ceremony'),
  "description": Text,
  "module_element_id": Integer | null,
  "academic_session_id": Integer | null,
  "participant_type": Enum('students', 'professors', 'all', 'external'),
  "status": Enum('pending', 'scheduled', 'completed', 'cancelled'),
  "created_at": DateTime,
  "updated_at": DateTime
}
```

### EventSchedule Model

```python
{
  "id": Integer,
  "event_id": Integer,
  "event_date": Date,
  "start_time": Time,
  "end_time": Time,
  "classroom_id": Integer | null,
  "supervisor_id": Integer | null,
  "capacity_needed": Integer | null,
  "registered_count": Integer,
  "blocks_regular_schedule": Boolean,
  "status": Enum('scheduled', 'completed', 'cancelled'),
  "notes": Text,
  "created_at": DateTime,
  "updated_at": DateTime
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Error message describing the validation failure"
}
```

### 404 Not Found
```json
{
  "error": "Event not found"
}
```

### 401 Unauthorized
```json
{
  "error": "Authentication required"
}
```

### 403 Forbidden
```json
{
  "error": "Admin access required"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "details": "Error details for debugging"
}
```

---

## Common HTTP Status Codes

- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Validation error
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error
