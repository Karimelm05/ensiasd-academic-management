# Phase 6: Event Management - Quick Start Guide

This guide will walk you through using the Phase 6 Event Management system to create and manage academic events.

## Prerequisites

1. **Database Migration**
   ```bash
   flask db upgrade
   ```

2. **Seed Initial Data**
   ```bash
   python scripts/seed/seed_events.py
   python scripts/seed/seed_event_schedules.py
   ```

3. **Admin Authentication**
   - Ensure you have admin credentials
   - All event management endpoints require admin access

## Quick Start Scenarios

### Scenario 1: Create an Exam Event

**Step 1: Create the Exam Event**

```bash
POST /api/admin/events
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "title": "Final Exam - Database Systems",
  "event_type": "exam",
  "description": "Comprehensive final exam covering SQL, normalization, transactions, and query optimization",
  "module_element_id": 5,
  "academic_session_id": 1,
  "participant_type": "students",
  "status": "pending"
}
```

**Response:**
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

**Step 2: Schedule the Exam**

```bash
POST /api/admin/event-schedules
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "event_id": 1,
  "event_date": "2024-06-15",
  "start_time": "14:00:00",
  "end_time": "16:00:00",
  "classroom_id": 3,
  "supervisor_id": 2,
  "capacity_needed": 50,
  "blocks_regular_schedule": true,
  "notes": "2-hour written exam. Students must bring ID cards."
}
```

**Response:**
```json
{
  "message": "Event schedule created successfully. Notifications sent.",
  "schedule": {
    "id": 1,
    "event_date": "2024-06-15",
    "start_time": "14:00:00",
    "end_time": "16:00:00",
    "status": "scheduled"
  }
}
```

**Step 3: Update Event Status**

```bash
PUT /api/admin/events/1
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "status": "scheduled"
}
```

---

### Scenario 2: Create a TP Session with Multiple Sessions

**Step 1: Create TP Event**

```bash
POST /api/admin/events
Authorization: Bearer <admin_token>

{
  "title": "TP: Web Development - REST APIs",
  "event_type": "tp_session",
  "description": "Hands-on practical work building RESTful APIs with Flask. Students will implement CRUD operations, authentication, and error handling.",
  "module_element_id": 12,
  "academic_session_id": 1,
  "participant_type": "students"
}
```

**Step 2: Schedule First Session**

```bash
POST /api/admin/event-schedules

{
  "event_id": 2,
  "event_date": "2024-03-10",
  "start_time": "08:00:00",
  "end_time": "10:00:00",
  "classroom_id": 5,
  "supervisor_id": 3,
  "capacity_needed": 30,
  "blocks_regular_schedule": true,
  "notes": "Session 1: Introduction to REST APIs and Flask basics"
}
```

**Step 3: Schedule Second Session**

```bash
POST /api/admin/event-schedules

{
  "event_id": 2,
  "event_date": "2024-03-17",
  "start_time": "08:00:00",
  "end_time": "10:00:00",
  "classroom_id": 5,
  "supervisor_id": 3,
  "capacity_needed": 30,
  "blocks_regular_schedule": true,
  "notes": "Session 2: Authentication and authorization"
}
```

**Step 4: Schedule Third Session**

```bash
POST /api/admin/event-schedules

{
  "event_id": 2,
  "event_date": "2024-03-24",
  "start_time": "08:00:00",
  "end_time": "10:00:00",
  "classroom_id": 5,
  "supervisor_id": 3,
  "capacity_needed": 30,
  "blocks_regular_schedule": true,
  "notes": "Session 3: Error handling and testing"
}
```

---

### Scenario 3: Create a Conference Event

**Step 1: Create Conference**

```bash
POST /api/admin/events

{
  "title": "AI in Education: Future Trends",
  "event_type": "conference",
  "description": "Guest lecture by Dr. Sarah Johnson on artificial intelligence applications in modern education. Topics include adaptive learning, automated grading, and personalized education.",
  "academic_session_id": 1,
  "participant_type": "all",
  "status": "pending"
}
```

**Note:** Conferences don't require `module_element_id`

**Step 2: Schedule Conference**

```bash
POST /api/admin/event-schedules

{
  "event_id": 3,
  "event_date": "2024-04-20",
  "start_time": "10:00:00",
  "end_time": "12:00:00",
  "classroom_id": 10,
  "supervisor_id": 5,
  "capacity_needed": 100,
  "blocks_regular_schedule": false,
  "notes": "Guest speaker: Dr. Sarah Johnson. Q&A session included."
}
```

**Note:** `blocks_regular_schedule: false` allows regular classes to continue

---

### Scenario 4: Check for Scheduling Conflicts

**Before scheduling, always check for conflicts:**

```bash
POST /api/admin/event-schedules/check-conflicts

{
  "event_date": "2024-03-10",
  "start_time": "08:00:00",
  "end_time": "10:00:00",
  "classroom_id": 5,
  "supervisor_id": 3
}
```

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
        "time": "08:00 - 10:00",
        "details": "Another event is scheduled in this classroom"
      }
    ],
    "supervisor": [
      {
        "type": "regular_schedule",
        "course": "Advanced Algorithms",
        "time": "08:00 - 10:00",
        "details": "Professor has a regular class"
      }
    ]
  }
}
```

---

### Scenario 5: View Upcoming Events

**Get all upcoming events:**

```bash
GET /api/admin/events/upcoming?days=30
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "events": [
    {
      "id": 2,
      "title": "TP: Web Development - REST APIs",
      "event_type": "tp_session",
      "next_session": "2024-03-10",
      "status": "scheduled"
    },
    {
      "id": 3,
      "title": "AI in Education: Future Trends",
      "event_type": "conference",
      "next_session": "2024-04-20",
      "status": "scheduled"
    }
  ]
}
```

---

### Scenario 6: Filter Events by Type

**Get all exams:**

```bash
GET /api/admin/events/type/exam
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "events": [
    {
      "id": 1,
      "title": "Final Exam - Database Systems",
      "event_type": "exam",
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

### Scenario 7: Get Event Schedules

**Get all schedules for a specific event:**

```bash
GET /api/admin/event-schedules/event/2
Authorization: Bearer <admin_token>
```

**Response:**
```json
{
  "schedules": [
    {
      "id": 2,
      "event_date": "2024-03-10",
      "start_time": "08:00:00",
      "end_time": "10:00:00",
      "classroom": {
        "id": 5,
        "name": "Lab A",
        "capacity": 35
      },
      "supervisor": {
        "id": 3,
        "name": "Prof. John Smith"
      },
      "capacity_needed": 30,
      "registered_count": 28,
      "status": "scheduled"
    },
    {
      "id": 3,
      "event_date": "2024-03-17",
      "start_time": "08:00:00",
      "end_time": "10:00:00",
      "classroom": {
        "id": 5,
        "name": "Lab A",
        "capacity": 35
      },
      "supervisor": {
        "id": 3,
        "name": "Prof. John Smith"
      },
      "capacity_needed": 30,
      "registered_count": 0,
      "status": "scheduled"
    }
  ]
}
```

---

## Common Tasks

### Update Event Schedule

```bash
PUT /api/admin/event-schedules/2

{
  "start_time": "09:00:00",
  "end_time": "11:00:00",
  "notes": "Time changed due to room conflict"
}
```

### Cancel Event Schedule

```bash
PUT /api/admin/event-schedules/2

{
  "status": "cancelled"
}
```

### Delete Event

```bash
DELETE /api/admin/events/1
```

**Note:** This will also delete all associated schedules

---

## Tips & Best Practices

### ✅ DO:
- Always check conflicts before scheduling
- Provide detailed descriptions for events
- Set appropriate capacity requirements
- Use meaningful notes for schedules
- Link exams and TP sessions to module elements
- Set `blocks_regular_schedule: true` for exams
- Update event status as it progresses

### ❌ DON'T:
- Schedule events without checking conflicts
- Exceed classroom capacity
- Forget to assign supervisors
- Schedule events on holidays
- Use generic event titles
- Leave out participant type

---

## Troubleshooting

### Issue: "Classroom capacity insufficient"
**Solution:** Choose a larger classroom or reduce `capacity_needed`

### Issue: "Classroom conflict detected"
**Solution:** Choose a different time slot or classroom

### Issue: "Supervisor not available"
**Solution:** Assign a different professor or reschedule

### Issue: "Module element required for exam"
**Solution:** Provide `module_element_id` when creating exam or TP session events

### Issue: "Notifications not sent"
**Solution:** Check that participants exist and have valid notification settings

---

## Next Steps

- 📖 Read [PHASE6_API_REFERENCE.md](PHASE6_API_REFERENCE.md) for complete API documentation
- 📚 Read [PHASE6_OVERVIEW.md](PHASE6_OVERVIEW.md) for system architecture
- 🔧 Explore [PHASE6_IMPLEMENTATION_SUMMARY.md](PHASE6_IMPLEMENTATION_SUMMARY.md) for technical details
