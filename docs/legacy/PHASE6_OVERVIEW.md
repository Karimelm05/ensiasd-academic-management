# Phase 6: Event Management System

## Overview

Phase 6 introduces a comprehensive event management system for handling various types of academic and institutional events including **Exams**, **TP Sessions** (Practical Work), **Conferences**, **Workshops**, and **Ceremonies**. This system provides intelligent scheduling, capacity management, conflict detection, and automated notifications.

## Key Features

### 1. Multiple Event Types

The system supports five distinct event types, each with specific characteristics:

- **📝 Exams**: Assessments linked to module elements with strict scheduling
- **🔬 TP Sessions**: Practical work sessions requiring equipment/lab capacity
- **🎤 Conferences**: Guest lectures, presentations, and panel discussions
- **🛠️ Workshops**: Interactive training sessions and skill-building activities
- **🎓 Ceremonies**: Institutional events like graduations and award ceremonies

### 2. Smart Event Management

- **Module Linkage**: Exams and TP sessions can be linked to specific module elements
- **Academic Session Filtering**: Events are associated with academic sessions
- **Participant Targeting**: Events can target students, professors, all, or external participants
- **Flexible Descriptions**: Rich text descriptions for event details
- **Status Tracking**: Events progress through pending → scheduled → completed → cancelled

### 3. Intelligent Scheduling

- **Time Slot Management**: Precise start and end times for event sessions
- **Capacity Validation**: Automatic validation of classroom capacity vs. required capacity
- **Supervisor Assignment**: Professors can be assigned to supervise event sessions
- **Room Allocation**: Automatic classroom assignment based on capacity needs
- **Registration Tracking**: Track number of registered participants

### 4. Conflict Detection & Prevention

The system includes sophisticated conflict checking:

- **Classroom Conflicts**: Detects if a classroom is already occupied during the requested time
- **Professor Conflicts**: Checks if the supervisor has other commitments during the event
- **Regular Schedule Conflicts**: Optionally blocks regular classes during event sessions
- **Multi-Level Validation**: Checks both event schedules and regular class schedules

### 5. Automated Notifications

- **Event Creation Alerts**: Notify relevant participants when new events are scheduled
- **Conflict Warnings**: Alert administrators of scheduling conflicts
- **Capacity Alerts**: Warn when classroom capacity is insufficient
- **Schedule Updates**: Notify participants of changes to event schedules

## Architecture

### Database Models

#### Event Model
```python
Event:
  - id: Primary key
  - title: Event name
  - event_type: Enum (exam, tp_session, conference, workshop, ceremony)
  - description: Detailed event description
  - module_element_id: Link to course element (for exams/TP sessions)
  - academic_session_id: Link to academic session
  - participant_type: Enum (students, professors, all, external)
  - status: Enum (pending, scheduled, completed, cancelled)
  - created_at, updated_at: Timestamps
```

#### EventSchedule Model
```python
EventSchedule:
  - id: Primary key
  - event_id: Foreign key to Event
  - event_date: Date of the event session
  - start_time: Session start time
  - end_time: Session end time
  - classroom_id: Assigned classroom
  - supervisor_id: Supervising professor
  - capacity_needed: Required capacity
  - registered_count: Current registrations
  - blocks_regular_schedule: Whether to block regular classes
  - status: Enum (scheduled, completed, cancelled)
  - notes: Additional notes
```

### API Endpoints

#### Event Management (8 endpoints)
```
GET    /api/admin/events              # List all events
POST   /api/admin/events              # Create new event
GET    /api/admin/events/{id}         # Get event details
PUT    /api/admin/events/{id}         # Update event
DELETE /api/admin/events/{id}         # Delete event
GET    /api/admin/events/type/{type}  # Filter by event type
GET    /api/admin/events/session/{id} # Filter by academic session
GET    /api/admin/events/upcoming     # Get upcoming events
```

#### Event Schedule Management (7 endpoints)
```
GET    /api/admin/event-schedules                      # List all schedules
POST   /api/admin/event-schedules                      # Create schedule
GET    /api/admin/event-schedules/{id}                 # Get schedule details
PUT    /api/admin/event-schedules/{id}                 # Update schedule
DELETE /api/admin/event-schedules/{id}                 # Delete schedule
POST   /api/admin/event-schedules/check-conflicts      # Check for conflicts
GET    /api/admin/event-schedules/event/{event_id}     # Get event schedules
```

## Workflows

### Creating an Exam Event

1. **Create Event**
   ```json
   POST /api/admin/events
   {
     "title": "Final Exam - Database Systems",
     "event_type": "exam",
     "description": "Comprehensive final exam",
     "module_element_id": 5,
     "academic_session_id": 1,
     "participant_type": "students",
     "status": "pending"
   }
   ```

2. **Schedule Exam Session**
   ```json
   POST /api/admin/event-schedules
   {
     "event_id": 1,
     "event_date": "2024-06-15",
     "start_time": "14:00:00",
     "end_time": "16:00:00",
     "classroom_id": 3,
     "supervisor_id": 2,
     "capacity_needed": 50,
     "blocks_regular_schedule": true
   }
   ```

3. **System Validation**
   - ✅ Checks classroom capacity (must be ≥ 50)
   - ✅ Checks supervisor availability
   - ✅ Checks classroom conflicts
   - ✅ Sends notifications to students and supervisor

### Creating a TP Session

1. **Create Event**
   ```json
   POST /api/admin/events
   {
     "title": "TP: Web Development - REST APIs",
     "event_type": "tp_session",
     "description": "Hands-on API development",
     "module_element_id": 12,
     "academic_session_id": 1,
     "participant_type": "students"
   }
   ```

2. **Schedule Multiple Sessions** (TP sessions often have multiple sessions)
   ```json
   POST /api/admin/event-schedules
   [
     {
       "event_id": 2,
       "event_date": "2024-03-10",
       "start_time": "08:00:00",
       "end_time": "10:00:00",
       "classroom_id": 5,
       "supervisor_id": 3,
       "capacity_needed": 30
     },
     {
       "event_id": 2,
       "event_date": "2024-03-17",
       "start_time": "08:00:00",
       "end_time": "10:00:00",
       "classroom_id": 5,
       "supervisor_id": 3,
       "capacity_needed": 30
     }
   ]
   ```

### Creating a Conference

1. **Create Event**
   ```json
   POST /api/admin/events
   {
     "title": "AI in Education: Future Trends",
     "event_type": "conference",
     "description": "Guest lecture on AI applications",
     "participant_type": "all",
     "academic_session_id": 1
   }
   ```

2. **Schedule Conference**
   ```json
   POST /api/admin/event-schedules
   {
     "event_id": 3,
     "event_date": "2024-04-20",
     "start_time": "10:00:00",
     "end_time": "12:00:00",
     "classroom_id": 10,
     "supervisor_id": 5,
     "capacity_needed": 100,
     "blocks_regular_schedule": false
   }
   ```

### Checking for Scheduling Conflicts

```json
POST /api/admin/event-schedules/check-conflicts
{
  "event_date": "2024-03-10",
  "start_time": "08:00:00",
  "end_time": "10:00:00",
  "classroom_id": 5,
  "supervisor_id": 3
}

Response:
{
  "has_conflicts": true,
  "conflicts": {
    "classroom": [
      {
        "type": "event_schedule",
        "event_title": "TP: Machine Learning",
        "time": "08:00 - 10:00"
      }
    ],
    "supervisor": []
  }
}
```

## Event Types & Use Cases

### 📝 Exams
- **Purpose**: Formal assessments for courses
- **Requirements**: Must be linked to module element
- **Scheduling**: Strict time slots, blocks regular classes
- **Capacity**: Fixed based on enrollment
- **Notifications**: All enrolled students + supervisor

### 🔬 TP Sessions
- **Purpose**: Hands-on practical work
- **Requirements**: Must be linked to module element
- **Scheduling**: Multiple sessions allowed, requires equipment
- **Capacity**: Limited by lab/equipment availability
- **Notifications**: Enrolled students + supervisor

### 🎤 Conferences
- **Purpose**: Guest lectures, presentations
- **Requirements**: Optional module linkage
- **Scheduling**: Single session, may not block regular classes
- **Capacity**: Large auditoriums preferred
- **Notifications**: All participants or targeted groups

### 🛠️ Workshops
- **Purpose**: Skill-building training sessions
- **Requirements**: Standalone events
- **Scheduling**: Multiple sessions, interactive format
- **Capacity**: Moderate, hands-on participation
- **Notifications**: Registered participants only

### 🎓 Ceremonies
- **Purpose**: Institutional events (graduations, awards)
- **Requirements**: Standalone events
- **Scheduling**: Single large sessions, blocks everything
- **Capacity**: Maximum capacity venues
- **Notifications**: All university members

## Integration with Existing Systems

### With Timetable Generation (Phase 5)
- Event schedules can block time slots during AI timetable generation
- `blocks_regular_schedule` flag prevents conflicts
- Manual override capability for special cases

### With Notification System (Phase 3)
- Automatic notification creation for event schedules
- Targeted notifications based on participant type
- Conflict warnings to administrators

### With Enrollment System (Phase 4)
- TP sessions use enrollment data for capacity
- Exams automatically notify enrolled students
- Capacity validation based on enrollments

## Best Practices

### Event Planning
1. ✅ Create events early to allow proper scheduling
2. ✅ Link exams and TP sessions to module elements
3. ✅ Set appropriate participant types
4. ✅ Provide detailed descriptions

### Scheduling
1. ✅ Always check conflicts before creating schedules
2. ✅ Validate classroom capacity matches needs
3. ✅ Ensure supervisor availability
4. ✅ Use `blocks_regular_schedule` appropriately

### Capacity Management
1. ✅ Set realistic capacity requirements
2. ✅ Monitor registration counts
3. ✅ Reserve buffer capacity for large events
4. ✅ Use appropriate classroom sizes

### Conflict Resolution
1. ✅ Check conflicts endpoint before scheduling
2. ✅ Resolve classroom conflicts first
3. ✅ Contact supervisor for availability issues
4. ✅ Document conflict resolutions in notes

## Security & Permissions

- All event management endpoints require admin authentication
- Event creation validates module element access
- Classroom assignments validated against permissions
- Supervisor assignments check professor status

## Performance Considerations

- Event queries indexed on `event_type` and `academic_session_id`
- Schedule queries indexed on `event_date` and `classroom_id`
- Conflict checking optimized with database indexes
- Notification creation batched for efficiency

## Future Enhancements

- 📧 Email notifications for event schedules
- 📊 Event attendance tracking
- 📱 Mobile app integration
- 🔔 Reminder notifications before events
- 📈 Event analytics and reporting
- 🗓️ iCalendar export
- 👥 Participant registration workflow
- ⭐ Event feedback and ratings
