# PHASE 5: AI-Powered Timetable Generation 🤖

## Overview

Phase 5 implements intelligent, automated timetable generation using **Google OR-Tools**, a powerful constraint satisfaction solver. This system can generate conflict-free schedules in seconds while respecting all constraints for professors, classrooms, and students.

## Why Google OR-Tools?

✅ **Pre-built for scheduling/timetabling** - Specifically designed for constraint satisfaction problems  
✅ **Handles all constraints** - Professor hours, room capacity, conflicts, availability  
✅ **Fast** - Generates schedules in seconds, not hours  
✅ **No training needed** - Define constraints, get solutions  
✅ **Production-ready** - Used by Google, Uber, airlines for real scheduling  

## Key Features

### 1. **Constraint Management**
- Define global scheduling rules (working days, time slots, breaks)
- Set professor constraints (max hours, availability)
- Configure classroom constraints (capacity, equipment)
- Manage student group constraints (conflicts, breaks)

### 2. **AI Generation Process**
- Multiple generation modes (full, partial, optimization)
- Real-time progress tracking
- Detailed logging of each step
- Automatic conflict detection and resolution

### 3. **Admin Review & Control**
- View generated schedules by major, professor, or classroom
- Identify and resolve conflicts
- Manual adjustments with override protection
- Lock schedules to prevent AI modifications

### 4. **Publishing System**
- Publish approved timetables to all users
- Automatic notifications for professors and students
- Email integration ready

---

## Implementation Structure

### Database Models

#### 1. **SchedulingConstraint**
Stores all constraint rules for generation:
```python
constraint_type: 'global', 'professor', 'classroom', 'student_group'
working_days: ["Monday", "Tuesday", ..., "Saturday"]
time_slot_start: 08:00
time_slot_end: 18:00
break_time_start: 12:00
break_time_end: 14:00
session_duration_options: [1.5, 2.0]  # hours
max_daily_hours_student: 6.0
min_break_between_sessions: 0.5  # 30 minutes
```

#### 2. **TimetableGenerationRequest**
Tracks each generation job:
```python
generation_id: UUID (unique identifier)
academic_session_id: Which semester/session
selected_majors: "all" or [1, 2, 3]
generation_mode: 'full_generation', 'partial_generation', 'optimization'
algorithm_choice: 'or_tools' (default)
priority_mode: 'balance_workload', 'minimize_conflicts', 'cost_optimization'
status: 'queued', 'in_progress', 'completed', 'failed'
total_schedules_created: 342
conflicts_resolved: 28
unresolved_conflicts: 3
success_rate: 91.2%
generation_time_seconds: 47.3
```

#### 3. **TimetableGenerationDetailLog**
Detailed logs for each generation step:
```python
step_name: "Data Collection", "Validation", "Solving"
step_status: "success", "failed", "warning"
message: Description of what happened
details: JSON with additional data
```

#### 4. **Enhanced Schedule Model**
```python
# New AI-specific fields
is_generated_by_ai: True/False
generation_id: Links to generation request
confidence_score: 0.0-1.0 (AI confidence)
manual_override: Admin made changes
lock_status: Prevent AI from modifying
```

#### 5. **Enhanced ScheduleConflict Model**
```python
conflict_type: 'professor_double_booking', 'classroom_double_booking', 
              'student_group_conflict', 'professor_unavailable'
severity: 'critical', 'warning', 'info'
resolution_status: 'pending', 'auto_resolved', 'manually_resolved'
```

---

## API Endpoints

### Constraint Management

#### GET `/api/v1/scheduling-constraints`
Get all scheduling constraints
```json
Response: [
  {
    "id": 1,
    "constraint_type": "global",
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
]
```

#### POST `/api/v1/scheduling-constraints`
Create new constraint
```json
Request: {
  "constraint_type": "global",
  "name": "Autumn 2025 Constraints",
  "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
  "time_slot_start": "08:00",
  "time_slot_end": "18:00",
  "break_time_start": "12:00",
  "break_time_end": "14:00",
  "session_duration_options": [1.5, 2.0],
  "max_daily_hours_student": 6.0,
  "min_break_between_sessions": 0.5
}
```

#### GET `/api/v1/scheduling-constraints/global`
Get active global constraint

#### POST `/api/v1/scheduling-constraints/global/default`
Create default global constraint (if none exists)

### Timetable Generation

#### POST `/api/v1/timetable-generation/requests`
Start new timetable generation
```json
Request: {
  "academic_session_id": 1,
  "selected_majors": "all",  // or [1, 2, 3]
  "generation_mode": "full_generation",
  "algorithm_choice": "or_tools",
  "priority_mode": "minimize_conflicts",
  "initiated_by_admin_id": 1
}

Response: {
  "message": "Timetable generation started",
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "request_id": 1
}
```

#### GET `/api/v1/timetable-generation/requests`
Get all generation requests (history)

#### GET `/api/v1/timetable-generation/requests/{request_id}`
Get detailed request with logs
```json
Response: {
  "id": 1,
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "total_schedules_created": 342,
  "unresolved_conflicts": 3,
  "success_rate": 91.2,
  "generation_time_seconds": 47.3,
  "logs": [
    {
      "step_name": "Data Collection",
      "step_status": "success",
      "message": "Loaded 85 assignments, 15 classrooms",
      "created_at": "2025-12-15T10:00:01Z"
    },
    {
      "step_name": "Model Building",
      "step_status": "success",
      "message": "Model built with 12750 variables",
      "created_at": "2025-12-15T10:00:05Z"
    }
  ]
}
```

#### GET `/api/v1/timetable-generation/{generation_id}/schedules`
Get all generated schedules
```json
Response: [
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
    "is_generated_by_ai": true
  }
]
```

#### GET `/api/v1/timetable-generation/{generation_id}/conflicts`
Get all conflicts for a generation
```json
Response: [
  {
    "id": 1,
    "conflict_type": "professor_double_booking",
    "severity": "critical",
    "description": "Professor Benali double-booked on Monday 10:00",
    "resolution_status": "pending",
    "schedule_info": {
      "date": "2025-09-15",
      "time": "10:00 - 12:00"
    }
  }
]
```

#### GET `/api/v1/timetable-generation/{generation_id}/statistics`
Get generation statistics
```json
Response: {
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

#### POST `/api/v1/timetable-generation/{generation_id}/publish`
Publish timetable to all users
```json
Response: {
  "message": "Timetable published successfully",
  "schedules_published": 342,
  "notifications_sent": 450
}
```

### Schedule Management

#### PUT `/api/v1/timetable-generation/schedules/{schedule_id}`
Manually update a schedule (admin override)
```json
Request: {
  "date": "2025-09-16",
  "start_time": "14:00",
  "end_time": "16:00",
  "room_id": 5,
  "lock_status": true,
  "updated_by_admin_id": 1
}
```

#### DELETE `/api/v1/timetable-generation/schedules/{schedule_id}`
Delete a schedule

#### POST `/api/v1/timetable-generation/conflicts/{conflict_id}/resolve`
Manually resolve a conflict
```json
Request: {
  "resolution_status": "manually_resolved",
  "resolution_notes": "Rescheduled to Tuesday",
  "resolved_by_admin_id": 1
}
```

---

## Workflow

### 5.1 Pre-Generation Setup

**Step 1: Create Default Constraints**
```bash
POST /api/v1/scheduling-constraints/global/default
```

**Step 2: Review/Customize Constraints**
```bash
GET /api/v1/scheduling-constraints/global
PUT /api/v1/scheduling-constraints/1
```

### 5.2 Initiate Generation

**Request Generation:**
```bash
POST /api/v1/timetable-generation/requests
{
  "academic_session_id": 1,
  "selected_majors": "all",
  "generation_mode": "full_generation",
  "priority_mode": "minimize_conflicts"
}
```

**Response:**
```json
{
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "request_id": 1
}
```

### 5.3 Monitor Progress

**Check Status:**
```bash
GET /api/v1/timetable-generation/requests/1
```

**View Logs:**
```json
{
  "status": "in_progress",
  "logs": [
    {"step_name": "Data Collection", "step_status": "success"},
    {"step_name": "Validation", "step_status": "success"},
    {"step_name": "Model Building", "step_status": "in_progress"}
  ]
}
```

### 5.4 Review Results

**View Schedules:**
```bash
GET /api/v1/timetable-generation/{generation_id}/schedules
```

**Check Conflicts:**
```bash
GET /api/v1/timetable-generation/{generation_id}/conflicts
```

**View Statistics:**
```bash
GET /api/v1/timetable-generation/{generation_id}/statistics
```

### 5.5 Manual Adjustments (if needed)

**Update Schedule:**
```bash
PUT /api/v1/timetable-generation/schedules/123
{
  "date": "2025-09-16",
  "start_time": "14:00",
  "room_id": 5,
  "lock_status": true
}
```

**Resolve Conflict:**
```bash
POST /api/v1/timetable-generation/conflicts/45/resolve
{
  "resolution_status": "manually_resolved",
  "resolution_notes": "Changed room"
}
```

### 5.6 Publish

**Publish to Users:**
```bash
POST /api/v1/timetable-generation/{generation_id}/publish
```

**Result:**
- All schedules marked as "published"
- Notifications sent to professors and students
- Email notifications triggered (if configured)

---

## OR-Tools Algorithm Details

### How It Works

1. **Variables**: For each assignment, creates boolean variables for all possible time/room combinations
2. **Constraints**: 
   - Each session scheduled exactly once
   - No professor double-booking
   - No classroom double-booking
   - No student group conflicts
   - Respect professor availability
   - Respect working hours and breaks

3. **Optimization**: Tries to:
   - Balance professor workload
   - Minimize classroom changes
   - Respect preferred time slots
   - Minimize gaps in schedules

### Performance

- **Small instances** (50 assignments): ~5 seconds
- **Medium instances** (200 assignments): ~30 seconds
- **Large instances** (500 assignments): ~2 minutes

---

## Error Handling

### Generation Failures

If generation fails:
1. Check logs: `GET /api/v1/timetable-generation/requests/{id}`
2. Common issues:
   - Insufficient classrooms
   - Impossible constraints (over-constrained)
   - Professor hours exceeded
   
3. Solutions:
   - Add more classrooms
   - Relax constraints
   - Reduce assignments
   - Use "partial_generation" mode

### Conflict Resolution

**Auto-resolvable conflicts**: System attempts automatic resolution  
**Manual resolution**: Admin must intervene for complex conflicts

---

## Best Practices

1. **Start with default constraints** - Test first, customize later
2. **Use full_generation mode** - For new semesters
3. **Use optimization mode** - To improve existing timetables
4. **Lock important schedules** - Prevent AI from modifying key classes
5. **Review conflicts immediately** - Easier to resolve early
6. **Test with small subset** - Select 1-2 majors first
7. **Publish only when satisfied** - Can regenerate before publishing

---

## Next Steps

After Phase 5 implementation:
- Install dependencies: `pip install ortools`
- Run migration: `flask db upgrade`
- Create default constraints: `POST /api/v1/scheduling-constraints/global/default`
- Start first generation!

---

## Support

For issues or questions:
- Check generation logs for detailed error messages
- Review constraint settings
- Verify all required data (professors, classrooms, assignments) exists
- Start with smaller dataset for testing

**Phase 5 Complete! 🎉**
