# Admin Phase 1 API Documentation

This documentation covers all the API endpoints for Phase 1: Initial System Setup by Admin.

## Base URL
```
http://localhost:5000/api/v1
```

---

## 1. Admin Authentication & Dashboard

### 1.1 Admin Login
**POST** `/admin/login`

Verifies admin credentials and returns admin information.

**Request Body:**
```json
{
  "email": "admin@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "message": "Login successful",
  "admin": {
    "id": 1,
    "user_id": 1,
    "name": "John Admin",
    "email": "admin@example.com",
    "department": "IT",
    "permissions": "full_access"
  }
}
```

### 1.2 Admin Dashboard
**GET** `/admin/dashboard`

Returns comprehensive dashboard data including statistics, active session, conflicts, and upcoming events.

**Response (200):**
```json
{
  "statistics": {
    "total_professors": 45,
    "total_students": 320,
    "total_classrooms": 25
  },
  "current_academic_session": {
    "id": 1,
    "name": "Autumn 2025",
    "academic_year": "2025-2026",
    "start_date": "2025-09-01",
    "end_date": "2026-01-31",
    "is_active": true
  },
  "timetable_generation_status": {
    "generation_id": "gen_001",
    "status": "completed",
    "algorithm": "genetic_algorithm",
    "success_rate": "95%",
    "time_seconds": "45"
  },
  "unresolved_conflicts": 3,
  "upcoming_events": [...]
}
```

---

## 2. Academic Session Management

### 2.1 Create Academic Session
**POST** `/academic-sessions`

Creates a new academic session.

**Request Body:**
```json
{
  "name": "Autumn 2025",
  "academic_year": "2025-2026",
  "start_date": "2025-09-01",
  "end_date": "2026-01-31",
  "is_active": true,
  "admin_id": 1,
  "send_notification": true
}
```

**Response (201):**
```json
{
  "message": "Academic session created successfully",
  "academic_session": {
    "id": 1,
    "name": "Autumn 2025",
    "academic_year": "2025-2026",
    "start_date": "2025-09-01",
    "end_date": "2026-01-31",
    "is_active": true,
    "created_by_admin_id": 1,
    "created_at": "2025-12-13 10:00:00",
    "updated_at": "2025-12-13 10:00:00"
  }
}
```

### 2.2 Get All Academic Sessions
**GET** `/academic-sessions`

### 2.3 Get Academic Session by ID
**GET** `/academic-sessions/{session_id}`

### 2.4 Get Active Academic Session
**GET** `/academic-sessions/active`

### 2.5 Update Academic Session
**PUT** `/academic-sessions/{session_id}`

### 2.6 Delete Academic Session
**DELETE** `/academic-sessions/{session_id}`

---

## 3. Major (Program) Management

### 3.1 Create Major
**POST** `/majors`

Creates a new major/program.

**Request Body:**
```json
{
  "name": "Computer Science",
  "description": "4-year program in computer science",
  "academic_year": "2025-2026",
  "semester": 1,
  "responsible_professor_id": 5,
  "admin_id": 1
}
```

**Response (201):**
```json
{
  "message": "Major created successfully",
  "major": {
    "id": 1,
    "name": "Computer Science",
    "description": "4-year program in computer science",
    "academic_year": "2025-2026",
    "semester": 1,
    "responsible_professor_id": 5,
    "created_by_admin_id": 1,
    "created_at": "2025-12-13 10:00:00",
    "updated_at": "2025-12-13 10:00:00"
  }
}
```

### 3.2 Get All Majors
**GET** `/majors`

### 3.3 Get Major by ID
**GET** `/majors/{major_id}`

### 3.4 Get Majors by Academic Year
**GET** `/majors/academic-year/{academic_year}`

### 3.5 Get Major's Modules
**GET** `/majors/{major_id}/modules`

### 3.6 Update Major
**PUT** `/majors/{major_id}`

### 3.7 Delete Major
**DELETE** `/majors/{major_id}`

---

## 4. Classroom Management

### 4.1 Create Classroom
**POST** `/classrooms`

Creates a new classroom.

**Request Body:**
```json
{
  "name": "Amphi A",
  "capacity": 150,
  "building": "Building A",
  "equipment": "Projector, Microphone, Sound System",
  "admin_id": 1
}
```

**Response (201):**
```json
{
  "message": "Classroom created successfully",
  "classroom": {
    "id": 1,
    "name": "Amphi A",
    "capacity": 150,
    "building": "Building A",
    "equipment": "Projector, Microphone, Sound System",
    "created_by_admin_id": 1,
    "created_at": "2025-12-13 10:00:00",
    "updated_at": "2025-12-13 10:00:00"
  }
}
```

### 4.2 Get All Classrooms
**GET** `/classrooms`

### 4.3 Get Classroom by ID
**GET** `/classrooms/{classroom_id}`

### 4.4 Get Classrooms by Building
**GET** `/classrooms/building/{building}`

### 4.5 Get Classrooms by Minimum Capacity
**GET** `/classrooms/capacity/{min_capacity}`

### 4.6 Get Available Classrooms
**GET** `/classrooms/available`

### 4.7 Update Classroom
**PUT** `/classrooms/{classroom_id}`

### 4.8 Delete Classroom
**DELETE** `/classrooms/{classroom_id}`

---

## 5. Module Management

### 5.1 Create Module
**POST** `/modules`

Creates a new module.

**Request Body:**
```json
{
  "name": "Data Structures",
  "code": "CS201",
  "description": "Study of algorithms and data structures",
  "credits": 6,
  "major_id": 1,
  "admin_id": 1
}
```

**Response (201):**
```json
{
  "message": "Module created successfully",
  "module": {
    "id": 1,
    "code": "CS201",
    "name": "Data Structures",
    "description": "Study of algorithms and data structures",
    "credits": 6,
    "major_id": 1,
    "created_by_admin_id": 1,
    "created_at": "2025-12-13 10:00:00",
    "updated_at": "2025-12-13 10:00:00"
  }
}
```

### 5.2 Get All Modules
**GET** `/modules`

### 5.3 Get Module by ID
**GET** `/modules/{module_id}`

### 5.4 Get Modules by Major
**GET** `/modules/major/{major_id}`

### 5.5 Get Module's Elements
**GET** `/modules/{module_id}/elements`

### 5.6 Update Module
**PUT** `/modules/{module_id}`

### 5.7 Delete Module
**DELETE** `/modules/{module_id}`

---

## 6. Element Management

### 6.1 Create Element
**POST** `/elements`

Creates a reusable element.

**Request Body:**
```json
{
  "name": "Data Structures Theory",
  "code": "CS201-COURS",
  "description": "Theoretical concepts of data structures"
}
```

**Response (201):**
```json
{
  "message": "Element created successfully",
  "element": {
    "id": 1,
    "code": "CS201-COURS",
    "name": "Data Structures Theory",
    "description": "Theoretical concepts of data structures",
    "created_at": "2025-12-13 10:00:00",
    "updated_at": "2025-12-13 10:00:00"
  }
}
```

### 6.2 Get All Elements
**GET** `/elements`

### 6.3 Get Element by ID
**GET** `/elements/{element_id}`

### 6.4 Get Element Usage
**GET** `/elements/{element_id}/usage`

### 6.5 Search Elements
**GET** `/elements/search/{query}`

### 6.6 Update Element
**PUT** `/elements/{element_id}`

### 6.7 Delete Element
**DELETE** `/elements/{element_id}`

---

## 7. Module-Element Association Management

### 7.1 Create Module-Element Association
**POST** `/module-elements`

Links modules to elements with teaching hour breakdown.

**Request Body:**
```json
{
  "module_id": 1,
  "element_id": 1,
  "cours_hours": 30,
  "td_hours": 20,
  "tp_hours": 20,
  "priority_level": 3,
  "preferred_time_slot": "morning"
}
```

**Response (201):**
```json
{
  "message": "Module-Element association created successfully",
  "module_element": {
    "id": 1,
    "module_id": 1,
    "element_id": 1,
    "cours_hours": 30,
    "td_hours": 20,
    "tp_hours": 20,
    "priority_level": 3,
    "preferred_time_slot": "morning",
    "created_at": "2025-12-13 10:00:00",
    "updated_at": "2025-12-13 10:00:00"
  }
}
```

### 7.2 Get All Module-Element Associations
**GET** `/module-elements`

### 7.3 Get Module-Element by ID
**GET** `/module-elements/{module_element_id}`

### 7.4 Get Module-Elements by Module
**GET** `/module-elements/module/{module_id}`

### 7.5 Get Module-Elements by Element
**GET** `/module-elements/element/{element_id}`

### 7.6 Update Module-Element Association
**PUT** `/module-elements/{module_element_id}`

### 7.7 Delete Module-Element Association
**DELETE** `/module-elements/{module_element_id}`

---

## Priority Levels
- **1**: Very Low
- **2**: Low
- **3**: Medium (default)
- **4**: High
- **5**: Very High

## Preferred Time Slots
- `morning`: 8:00 AM - 12:00 PM
- `afternoon`: 12:00 PM - 5:00 PM
- `evening`: 5:00 PM - 9:00 PM
- `any`: No preference

---

## Error Responses

All endpoints return appropriate HTTP status codes:
- **200**: Success
- **201**: Created
- **400**: Bad Request
- **401**: Unauthorized
- **404**: Not Found
- **500**: Internal Server Error

Error response format:
```json
{
  "error": "Error message description"
}
```
