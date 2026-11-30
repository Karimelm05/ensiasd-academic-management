# Phase 5: Quick Start Guide 🚀

## Installation & Setup

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

This will install:
- `ortools` - Google's constraint solver
- All existing dependencies

### 2. Run Database Migration
```bash
flask db upgrade
```

This creates:
- `scheduling_constraints` table
- `timetable_generation_requests` table
- `timetable_generation_detail_logs` table
- Updates `schedules` and `schedule_conflicts` tables

### 3. Start the Server
```bash
python run.py
```

---

## First-Time Setup

### Create Default Global Constraints

```bash
POST http://localhost:5000/api/v1/scheduling-constraints/global/default
```

**Response:**
```json
{
  "message": "Default global constraint created successfully",
  "constraint_id": 1
}
```

**Default Settings:**
- Working Days: Monday - Saturday
- Hours: 08:00 - 18:00
- Break: 12:00 - 14:00
- Session Duration: 1.5h or 2h
- Max Daily Hours (Student): 6h
- Min Break Between Sessions: 30 min

---

## Generate Your First Timetable

### Step 1: Check Prerequisites

Ensure you have:
- ✅ Active academic session
- ✅ Professors assigned to modules
- ✅ Classrooms created
- ✅ Students enrolled (optional but recommended)

### Step 2: Initiate Generation

```bash
POST http://localhost:5000/api/v1/timetable-generation/requests
Content-Type: application/json

{
  "academic_session_id": 1,
  "selected_majors": "all",
  "generation_mode": "full_generation",
  "algorithm_choice": "or_tools",
  "priority_mode": "minimize_conflicts",
  "initiated_by_admin_id": 1
}
```

**Response:**
```json
{
  "message": "Timetable generation started",
  "generation_id": "550e8400-e29b-41d4-a716-446655440000",
  "request_id": 1
}
```

### Step 3: Monitor Progress

```bash
GET http://localhost:5000/api/v1/timetable-generation/requests/1
```

**Response:**
```json
{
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
      "message": "Loaded 85 assignments, 15 classrooms"
    },
    {
      "step_name": "Model Building",
      "step_status": "success",
      "message": "Model built with 12750 variables"
    },
    {
      "step_name": "Solving",
      "step_status": "success",
      "message": "Solution found!"
    }
  ]
}
```

### Step 4: Review Results

**View Schedules:**
```bash
GET http://localhost:5000/api/v1/timetable-generation/550e8400-e29b-41d4-a716-446655440000/schedules
```

**Check Conflicts:**
```bash
GET http://localhost:5000/api/v1/timetable-generation/550e8400-e29b-41d4-a716-446655440000/conflicts
```

**View Statistics:**
```bash
GET http://localhost:5000/api/v1/timetable-generation/550e8400-e29b-41d4-a716-446655440000/statistics
```

### Step 5: Resolve Any Conflicts (if needed)

**Manual Schedule Update:**
```bash
PUT http://localhost:5000/api/v1/timetable-generation/schedules/123
Content-Type: application/json

{
  "date": "2025-09-16",
  "start_time": "14:00",
  "end_time": "16:00",
  "room_id": 5,
  "lock_status": true,
  "updated_by_admin_id": 1
}
```

**Resolve Conflict:**
```bash
POST http://localhost:5000/api/v1/timetable-generation/conflicts/45/resolve
Content-Type: application/json

{
  "resolution_status": "manually_resolved",
  "resolution_notes": "Moved to different classroom",
  "resolved_by_admin_id": 1
}
```

### Step 6: Publish Timetable

```bash
POST http://localhost:5000/api/v1/timetable-generation/550e8400-e29b-41d4-a716-446655440000/publish
```

**Response:**
```json
{
  "message": "Timetable published successfully",
  "schedules_published": 342,
  "notifications_sent": 450
}
```

---

## Common Use Cases

### Use Case 1: Generate for Specific Majors

```json
POST /api/v1/timetable-generation/requests
{
  "academic_session_id": 1,
  "selected_majors": [1, 2],  // Only these majors
  "generation_mode": "full_generation",
  "priority_mode": "minimize_conflicts"
}
```

### Use Case 2: Optimize Existing Timetable

```json
POST /api/v1/timetable-generation/requests
{
  "academic_session_id": 1,
  "selected_majors": "all",
  "generation_mode": "optimization",  // Improve existing
  "priority_mode": "balance_workload"
}
```

### Use Case 3: Fill Gaps (Partial Generation)

```json
POST /api/v1/timetable-generation/requests
{
  "academic_session_id": 1,
  "selected_majors": "all",
  "generation_mode": "partial_generation",  // Only unscheduled
  "priority_mode": "cost_optimization"
}
```

### Use Case 4: Customize Constraints

```bash
PUT http://localhost:5000/api/v1/scheduling-constraints/1
Content-Type: application/json

{
  "working_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
  "time_slot_start": "09:00",
  "time_slot_end": "17:00",
  "break_time_start": "13:00",
  "break_time_end": "14:00",
  "max_daily_hours_student": 5.0
}
```

---

## Testing the System

### Test Data Setup

1. **Create Academic Session:**
```bash
POST /api/v1/academic-sessions
{
  "name": "Autumn 2025",
  "academic_year": "2025-2026",
  "start_date": "2025-09-01",
  "end_date": "2025-12-31",
  "is_active": true
}
```

2. **Create Classrooms:**
```bash
POST /api/v1/classrooms
{
  "name": "Amphi A",
  "capacity": 200,
  "building": "Main Building",
  "equipment": "Projector, Microphone"
}
```

3. **Assign Professors:**
```bash
POST /api/v1/teaching-assignments
{
  "professor_id": 1,
  "module_element_id": 1,
  "type": "cours"
}
```

4. **Enroll Students** (optional):
```bash
POST /api/v1/enrollments
{
  "student_id": 1,
  "module_element_id": 1,
  "academic_session_id": 1
}
```

---

## Troubleshooting

### Issue: Generation Fails Immediately

**Check:**
```bash
GET /api/v1/timetable-generation/requests/1
```

**Common Causes:**
- No professor assignments exist
- No classrooms available
- Academic session not found

**Solution:**
- Verify data with: `GET /api/v1/teaching-assignments`
- Check classrooms: `GET /api/v1/classrooms`

### Issue: No Solution Found

**Error:**
```json
{
  "status": "failed",
  "error_message": "No feasible solution found"
}
```

**Causes:**
- Over-constrained (impossible to satisfy all constraints)
- Insufficient classrooms for capacity
- Professor availability too restrictive

**Solutions:**
1. Relax constraints:
   - Increase working hours
   - Add more classrooms
   - Reduce max daily hours requirement

2. Check logs for specific constraint violations

### Issue: Too Many Conflicts

**If you see many conflicts:**

1. **Check Constraint Settings:**
```bash
GET /api/v1/scheduling-constraints/global
```

2. **Adjust Time Slots:**
```bash
PUT /api/v1/scheduling-constraints/1
{
  "time_slot_end": "19:00"  // Extend hours
}
```

3. **Add More Classrooms:**
```bash
POST /api/v1/classrooms
```

4. **Re-generate:**
```bash
POST /api/v1/timetable-generation/requests
```

---

## Performance Tips

1. **Start Small**: Test with 1-2 majors first
2. **Parallel Sessions**: Enable concurrent sessions for large batches
3. **Constraint Tuning**: Start loose, tighten gradually
4. **Lock Critical Schedules**: Prevent regeneration of important classes
5. **Incremental Updates**: Use partial generation for changes

---

## Next Steps

✅ Complete Phase 5 Setup  
✅ Test with sample data  
✅ Generate first timetable  
✅ Review and adjust constraints  
⬜ Integrate with frontend  
⬜ Add email notifications  
⬜ Implement professor/student views  

---

## API Testing with cURL

### Create Default Constraints
```bash
curl -X POST http://localhost:5000/api/v1/scheduling-constraints/global/default
```

### Start Generation
```bash
curl -X POST http://localhost:5000/api/v1/timetable-generation/requests \
  -H "Content-Type: application/json" \
  -d '{
    "academic_session_id": 1,
    "selected_majors": "all",
    "generation_mode": "full_generation",
    "priority_mode": "minimize_conflicts",
    "initiated_by_admin_id": 1
  }'
```

### Check Status
```bash
curl http://localhost:5000/api/v1/timetable-generation/requests/1
```

### View Schedules
```bash
curl http://localhost:5000/api/v1/timetable-generation/GENERATION_ID/schedules
```

### Publish
```bash
curl -X POST http://localhost:5000/api/v1/timetable-generation/GENERATION_ID/publish
```

---

**You're all set! Happy scheduling! 🎉**
