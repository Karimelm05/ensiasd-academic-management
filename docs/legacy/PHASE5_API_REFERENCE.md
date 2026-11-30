# Phase 5: API Reference

Complete API documentation for AI-Powered Timetable Generation endpoints.

---

## Base URL
```
http://localhost:5000/api/v1
```

---

## Scheduling Constraints API

### List All Constraints

**Endpoint:** `GET /scheduling-constraints`

**Description:** Retrieve all scheduling constraints

**Response:**
```json
[
  {
    "id": 1,
    "constraint_type": "global",
    "name": "Default Global Constraints",
    "description": "Default scheduling constraints for the system",
    "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
    "time_slot_start": "08:00",
    "time_slot_end": "18:00",
    "break_time_start": "12:00",
    "break_time_end": "14:00",
    "session_duration_options": [1.5, 2.0],
    "max_daily_hours_student": 6.0,
    "min_break_between_sessions": 0.5,
    "rules": null,
    "is_active": true,
    "priority": 10,
    "created_at": "2025-12-15T10:00:00Z"
  }
]
```

---

### Get Constraint by ID

**Endpoint:** `GET /scheduling-constraints/{constraint_id}`

**Parameters:**
- `constraint_id` (path, integer) - Constraint ID

**Response:**
```json
{
  "id": 1,
  "constraint_type": "global",
  "name": "Default Global Constraints",
  "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
  "time_slot_start": "08:00",
  "time_slot_end": "18:00",
  "is_active": true
}
```

**Error Responses:**
- `404 Not Found` - Constraint not found

---

### Create Constraint

**Endpoint:** `POST /scheduling-constraints`

**Request Body:**
```json
{
  "constraint_type": "global",
  "name": "Spring 2026 Constraints",
  "description": "Custom constraints for spring semester",
  "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday"],
  "time_slot_start": "09:00",
  "time_slot_end": "17:00",
  "break_time_start": "12:00",
  "break_time_end": "13:00",
  "session_duration_options": [2.0],
  "max_daily_hours_student": 5.0,
  "min_break_between_sessions": 0.5,
  "is_active": true,
  "priority": 8
}
```

**Response:**
```json
{
  "message": "Constraint created successfully",
  "constraint_id": 2
}
```

**Validation:**
- `constraint_type` required: "global", "professor", "classroom", "student_group"
- `name` required: string (max 128 chars)
- Times in format: "HH:MM"

---

### Update Constraint

**Endpoint:** `PUT /scheduling-constraints/{constraint_id}`

**Request Body:** (partial updates allowed)
```json
{
  "time_slot_start": "08:30",
  "time_slot_end": "18:30",
  "max_daily_hours_student": 7.0
}
```

**Response:**
```json
{
  "message": "Constraint updated successfully"
}
```

---

### Delete Constraint

**Endpoint:** `DELETE /scheduling-constraints/{constraint_id}`

**Response:**
```json
{
  "message": "Constraint deleted successfully"
}
```

---

### Get Global Constraint

**Endpoint:** `GET /scheduling-constraints/global`

**Description:** Get the active global constraint (should be only one)

**Response:**
```json
{
  "id": 1,
  "name": "Default Global Constraints",
  "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
  "time_slot_start": "08:00",
  "time_slot_end": "18:00",
  "break_time_start": "12:00",
  "break_time_end": "14:00",
  "session_duration_options": [1.5, 2.0],
  "max_daily_hours_student": 6.0,
  "min_break_between_sessions": 0.5
}
```

---

### Create Default Global Constraint

**Endpoint:** `POST /scheduling-constraints/global/default`

**Description:** Creates default global constraint if none exists

**Response:**
```json
{
  "message": "Default global constraint created successfully",
  "constraint_id": 1
}
```

---

## Timetable Generation API

### List All Generation Requests

**Endpoint:** `GET /timetable-generation/requests`

**Description:** Get all timetable generation requests (history)

**Response:**
```json
[
  {
    "id": 1,
    "generation_id": "550e8400-e29b-41d4-a716-446655440000",
    "academic_session_id": 1,
    "academic_session_name": "Autumn 2025",
    "selected_majors": "\"all\"",
    "generation_mode": "full_generation",
    "algorithm_choice": "or_tools",
    "priority_mode": "minimize_conflicts",
    "status": "completed",
    "total_schedules_created": 342,
    "conflicts_resolved": 28,
    "unresolved_conflicts": 3,
    "success_rate": 91.2,
    "generation_time_seconds": 47.3,
    "initiated_by": "Admin User",
    "started_at": "2025-12-15T10:00:00Z",
    "completed_at": "2025-12-15T10:00:47Z",
    "created_at": "2025-12-15T09:59:55Z"
  }
]
```

---

### Get Generation Request Details

**Endpoint:** `GET /timetable-generation/requests/{request_id}`

**Description:** Get detailed request information with logs

**Response:**
```json
{
  "id": 1,
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "academic_session_id": 1,
  "academic_session_name": "Autumn 2025",
  "status": "completed",
  "total_schedules_created": 342,
  "unresolved_conflicts": 3,
  "success_rate": 91.2,
  "generation_time_seconds": 47.3,
  "error_message": null,
  "logs": [
    {
      "id": 1,
      "step_name": "Data Collection",
      "step_status": "success",
      "message": "Loaded 85 assignments, 15 classrooms",
      "details": {
        "assignments_count": 85,
        "classrooms_count": 15,
        "enrollments_count": 450
      },
      "created_at": "2025-12-15T10:00:01Z"
    },
    {
      "id": 2,
      "step_name": "Constraint Validation",
      "step_status": "success",
      "message": "Validation complete. 0 issues found.",
      "details": {"issues": []},
      "created_at": "2025-12-15T10:00:02Z"
    }
  ]
}
```

---

### Create Generation Request

**Endpoint:** `POST /timetable-generation/requests`

**Description:** Create and start new timetable generation

**Request Body:**
```json
{
  "academic_session_id": 1,
  "selected_majors": "all",
  "generation_mode": "full_generation",
  "algorithm_choice": "or_tools",
  "priority_mode": "minimize_conflicts",
  "initiated_by_admin_id": 1
}
```

**Parameters:**
- `academic_session_id` (required): ID of academic session
- `selected_majors` (required): "all" or array of major IDs [1, 2, 3]
- `generation_mode` (required): 
  - `full_generation` - Generate from scratch
  - `partial_generation` - Fill gaps
  - `optimization` - Improve existing
- `algorithm_choice` (optional): Default "or_tools"
- `priority_mode` (required):
  - `balance_workload` - Distribute evenly
  - `minimize_conflicts` - Safety first
  - `cost_optimization` - Reduce costs
- `initiated_by_admin_id` (optional): Admin ID

**Response:**
```json
{
  "message": "Timetable generation started",
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "request_id": 1
}
```

**Notes:**
- Generation runs asynchronously in background
- Use request_id to check status
- Typical duration: 10 seconds - 5 minutes depending on size

---

### Cancel Generation

**Endpoint:** `POST /timetable-generation/requests/{request_id}/cancel`

**Description:** Cancel a running generation

**Response:**
```json
{
  "message": "Generation cancelled successfully"
}
```

**Error Responses:**
- `400 Bad Request` - Cannot cancel completed generation
- `404 Not Found` - Request not found

---

### Get Generated Schedules

**Endpoint:** `GET /timetable-generation/{generation_id}/schedules`

**Description:** Get all schedules for a generation

**Response:**
```json
[
  {
    "id": 1,
    "date": "2025-09-15",
    "start_time": "08:00",
    "end_time": "10:00",
    "session_type": "cours",
    "professor_name": "Dr. Benali",
    "module_name": "Algorithms",
    "classroom_name": "Amphi A",
    "status": "scheduled",
    "confidence_score": 0.95,
    "is_generated_by_ai": true,
    "manual_override": false,
    "lock_status": false
  },
  {
    "id": 2,
    "date": "2025-09-15",
    "start_time": "10:00",
    "end_time": "12:00",
    "session_type": "td",
    "professor_name": "Dr. Alami",
    "module_name": "Algorithms",
    "classroom_name": "Room 201",
    "status": "scheduled",
    "confidence_score": 0.93,
    "is_generated_by_ai": true,
    "manual_override": false,
    "lock_status": false
  }
]
```

---

### Get Generation Conflicts

**Endpoint:** `GET /timetable-generation/{generation_id}/conflicts`

**Description:** Get all conflicts for a generation

**Response:**
```json
[
  {
    "id": 1,
    "conflict_type": "professor_double_booking",
    "severity": "critical",
    "description": "Professor Benali double-booked",
    "resolution_status": "pending",
    "schedule_id": 45,
    "schedule_info": {
      "date": "2025-09-15",
      "time": "10:00 - 12:00"
    },
    "conflicting_schedule_id": 67,
    "conflicting_schedule_info": {
      "date": "2025-09-15",
      "time": "10:00 - 12:00"
    },
    "resolved_at": null
  }
]
```

**Conflict Types:**
- `professor_double_booking` - Same professor, same time
- `classroom_double_booking` - Same room, same time
- `student_group_conflict` - Same group, same time
- `professor_unavailable` - Professor marked unavailable
- `capacity_exceeded` - Classroom too small
- `time_constraint_violation` - Outside allowed hours

**Severity Levels:**
- `critical` - Must be resolved
- `warning` - Should be reviewed
- `info` - For information only

---

### Get Generation Statistics

**Endpoint:** `GET /timetable-generation/{generation_id}/statistics`

**Description:** Get statistics for a generated timetable

**Response:**
```json
{
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "total_schedules": 342,
  "cours_sessions": 120,
  "td_sessions": 150,
  "tp_sessions": 72,
  "total_conflicts": 3,
  "resolved_conflicts": 0,
  "unresolved_conflicts": 3,
  "success_rate": 91.2,
  "generation_time": 47.3
}
```

---

### Publish Timetable

**Endpoint:** `POST /timetable-generation/{generation_id}/publish`

**Description:** Publish timetable to all users and send notifications

**Response:**
```json
{
  "message": "Timetable published successfully",
  "schedules_published": 342,
  "notifications_sent": 450
}
```

**Effects:**
- All schedules marked as "published"
- Notifications created for all professors
- Notifications created for all students
- Email notifications triggered (if configured)

**Error Responses:**
- `400 Bad Request` - Generation not completed
- `404 Not Found` - Generation not found

---

### Update Schedule (Manual Override)

**Endpoint:** `PUT /timetable-generation/schedules/{schedule_id}`

**Description:** Manually update a schedule (admin override)

**Request Body:**
```json
{
  "date": "2025-09-16",
  "start_time": "14:00",
  "end_time": "16:00",
  "room_id": 5,
  "lock_status": true,
  "updated_by_admin_id": 1
}
```

**Response:**
```json
{
  "message": "Schedule updated successfully"
}
```

**Notes:**
- Sets `manual_override` to `true`
- If `lock_status` is `true`, AI won't modify in future generations

---

### Delete Schedule

**Endpoint:** `DELETE /timetable-generation/schedules/{schedule_id}`

**Description:** Delete a schedule

**Response:**
```json
{
  "message": "Schedule deleted successfully"
}
```

---

### Resolve Conflict

**Endpoint:** `POST /timetable-generation/conflicts/{conflict_id}/resolve`

**Description:** Manually resolve a conflict

**Request Body:**
```json
{
  "resolution_status": "manually_resolved",
  "resolution_notes": "Changed classroom to Amphi B",
  "resolved_by_admin_id": 1
}
```

**Parameters:**
- `resolution_status` (required):
  - `manually_resolved` - Admin fixed it
  - `auto_resolved` - System fixed it
  - `ignored` - Acceptable conflict
- `resolution_notes` (optional): Explanation
- `resolved_by_admin_id` (optional): Admin ID

**Response:**
```json
{
  "message": "Conflict resolved successfully"
}
```

---

## Error Codes

### 400 Bad Request
```json
{
  "error": "No data provided"
}
```

### 404 Not Found
```json
{
  "error": "Generation request not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Database connection failed"
}
```

---

## Rate Limits

No rate limits currently implemented.

---

## Authentication

Authentication not yet implemented. All endpoints are currently open.

**Recommendation:** Add JWT authentication before production deployment.

---

## Pagination

Not implemented. All endpoints return complete results.

**Recommendation:** Add pagination for large result sets:
```
GET /timetable-generation/requests?page=1&limit=50
```

---

## Webhooks

Not implemented.

**Future Enhancement:** Webhook notifications when generation completes:
```json
{
  "event": "generation.completed",
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "schedules_created": 342
}
```

---

## Example Workflows

### Complete Timetable Generation Workflow

```bash
# 1. Create constraints (one-time)
POST /scheduling-constraints/global/default

# 2. Start generation
POST /timetable-generation/requests
{
  "academic_session_id": 1,
  "selected_majors": "all",
  "generation_mode": "full_generation",
  "priority_mode": "minimize_conflicts"
}
# Returns: {"generation_id": "abc-123", "request_id": 1}

# 3. Check status
GET /timetable-generation/requests/1
# Wait for status: "completed"

# 4. Review schedules
GET /timetable-generation/abc-123/schedules

# 5. Check conflicts
GET /timetable-generation/abc-123/conflicts

# 6. Resolve conflicts (if any)
POST /timetable-generation/conflicts/1/resolve
{
  "resolution_status": "manually_resolved"
}

# 7. View statistics
GET /timetable-generation/abc-123/statistics

# 8. Publish
POST /timetable-generation/abc-123/publish
```

---

**End of API Reference**
