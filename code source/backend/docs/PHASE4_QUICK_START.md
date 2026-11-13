# PHASE 4: Teaching Assignments - Quick Start Guide

## Quick Overview
Phase 4 enables administrators to assign professors to module elements (courses, TDs, TPs) with automatic workload validation and cost calculation.

## Prerequisites
1. Flask server running on `http://localhost:5000`
2. Database migrated: `flask db upgrade`
3. Seed data loaded (academic sessions, professors, modules, etc.)

## Common Use Cases

### 1. View All Teaching Assignments
```bash
curl http://localhost:5000/teaching-assignments
```

### 2. Find Module Elements That Need Professors
```bash
curl http://localhost:5000/teaching-assignments/unassigned
```

**Response:**
```json
{
  "count": 5,
  "unassigned_module_elements": [
    {
      "id": 3,
      "module_name": "Data Structures",
      "element_name": "Theory",
      "cours_hours": 2,
      "td_hours": 3,
      "tp_hours": 3,
      "missing_assignments": ["cours", "td", "tp"],
      "priority_level": 1
    }
  ]
}
```

### 3. Find Available Professors
```bash
# All available professors
curl http://localhost:5000/teaching-assignments/available-professors

# Professors who can teach 2 hours of cours
curl "http://localhost:5000/teaching-assignments/available-professors?type=cours&hours=2"
```

### 4. Assign Professor to Module Element
```bash
curl -X POST http://localhost:5000/teaching-assignments \
  -H "Content-Type: application/json" \
  -d '{
    "professor_id": 1,
    "module_element_id": 3,
    "type": "cours"
  }'
```

**Success Response:**
```json
{
  "message": "Teaching assignment created successfully",
  "assignment": {
    "id": 15,
    "module_element_id": 3,
    "professor_id": 1,
    "subject_type": "cours",
    "hours": 2,
    "weighted_hours": 2.0,
    "cost": 300.0
  },
  "professor_workload": {
    "total_weighted_hours": 7.5,
    "max_hours": 10.0,
    "remaining_hours": 2.5
  }
}
```

**Error Response (Exceeded Limit):**
```json
{
  "error": "Cannot assign - would exceed professor type hour limit",
  "professor_type": "Professeur Assistant",
  "max_hours": 10.0,
  "current_weighted_hours": 9.5,
  "assignment_weighted_hours": 2.0,
  "would_be_total": 11.5
}
```

### 5. Check Professor's Workload
```bash
curl http://localhost:5000/professors/1/assignments
```

**Response:**
```json
{
  "professor_id": 1,
  "professor_name": "Dr. Ahmed Benali",
  "professor_type": "Professeur Assistant",
  "max_hours": 10.0,
  "total_weighted_hours": 9.5,
  "remaining_hours": 0.5,
  "utilization_percentage": 95.0,
  "breakdown": {
    "cours_hours": 2,
    "cours_weighted": 2.0,
    "td_hours": 3,
    "td_weighted": 4.5,
    "tp_hours": 3,
    "tp_weighted": 3.0
  },
  "total_cost": 1425.0,
  "assignments": [...]
}
```

### 6. Check Module Element Coverage
```bash
curl http://localhost:5000/module-elements/3/assignments
```

**Response:**
```json
{
  "module_element_id": 3,
  "module_element_name": "Data Structures - Theory",
  "cours_hours": 2,
  "td_hours": 3,
  "tp_hours": 3,
  "assignments": [
    {
      "id": 15,
      "professor_name": "Dr. Ahmed Benali",
      "subject_type": "cours",
      "hours": 2,
      "weighted_hours": 2.0
    }
  ],
  "coverage": {
    "cours_assigned": true,
    "td_assigned": false,
    "tp_assigned": false
  }
}
```

### 7. Get Teaching Cost Summary
```bash
curl http://localhost:5000/teaching-assignments/cost-summary
```

**Response:**
```json
{
  "total_cost": 4275.0,
  "professors": [
    {
      "professor_name": "Dr. Ahmed Benali",
      "total_weighted_hours": 9.5,
      "hourly_cost": 150.0,
      "total_cost": 1425.0
    }
  ],
  "count": 3
}
```

### 8. Delete Teaching Assignment
```bash
curl -X DELETE http://localhost:5000/teaching-assignments/15
```

**Response:**
```json
{
  "message": "Teaching assignment deleted successfully",
  "removed_weighted_hours": 2.0,
  "professor_remaining_hours": 7.5
}
```

## Understanding Weighted Hours

### Formula:
```
Weighted Hours = Actual Hours × Subject Type Weight
```

### Default Weights (from ProfessorType):
- **Cours**: 1.0 (lectures)
- **TD**: 1.5 (practical work sessions - more demanding)
- **TP**: 1.0 (lab work)

### Example:
A professor teaching:
- 2h cours → 2 × 1.0 = 2h weighted
- 3h TD → 3 × 1.5 = 4.5h weighted
- 2h TP → 2 × 1.0 = 2h weighted

**Total:** 2 + 4.5 + 2 = 8.5h weighted

If professor type max is 10h → ✓ Can still take 1.5h more assignments

## Professor Type Constraints

Common professor types and limits:
- **Professeur Titulaire**: 15h max
- **Professeur Assistant**: 10h max
- **Vacataire**: 20h max (paid hourly)

## Cost Calculation

Only applies to **vacataire** (hourly-paid) professors:

```
Cost = Total Weighted Hours × Hourly Rate
```

**Example:**
- Weighted hours: 9.5h
- Hourly rate: 150 MAD/h
- **Weekly cost:** 9.5 × 150 = 1,425 MAD

## Assignment Workflow

1. **Identify Needs:**
   - GET `/teaching-assignments/unassigned`
   - Look at `missing_assignments` field

2. **Find Suitable Professor:**
   - GET `/teaching-assignments/available-professors?type=cours&hours=2`
   - Check `remaining_hours` for each professor

3. **Create Assignment:**
   - POST `/teaching-assignments`
   - Provide: `professor_id`, `module_element_id`, `type`

4. **Verify:**
   - GET `/professors/{id}/assignments` - Check workload
   - GET `/module-elements/{id}/assignments` - Check coverage

5. **Adjust if Needed:**
   - DELETE `/teaching-assignments/{id}` if wrong
   - Try different professor or subject type

## Validation Rules

The system automatically validates:
- ✓ Professor exists
- ✓ Module element exists
- ✓ Professor has a type assigned
- ✓ Subject type is valid (cours/td/tp)
- ✓ Module element has hours for that subject type
- ✓ No duplicate assignments
- ✓ **Workload limit not exceeded**

## Testing the System

Run the comprehensive test suite:
```bash
python test_phase4.py
```

Tests include:
- Creating assignments
- Workload validation
- Cost calculations
- Error handling
- Edge cases

## Common Errors

### "Professor does not have a professor type assigned"
**Solution:** Assign a professor type first via `/professors/{id}` PUT request

### "Module element has no cours hours defined"
**Solution:** Update module element to set `cours_hours`, `td_hours`, or `tp_hours`

### "Cannot assign - would exceed professor type hour limit"
**Solution:** 
- Choose a different professor
- Delete some existing assignments from this professor
- Change professor type to one with higher limit

### "This assignment already exists"
**Solution:** Delete the existing assignment first, or assign a different subject type

## Next Steps

After assignments are complete:
- **Phase 5:** Timetable generation using these assignments
- The system will schedule specific times for each assignment
- Respect professor availability
- Avoid classroom conflicts
- Optimize for student convenience

## API Endpoints Summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/teaching-assignments` | All assignments |
| POST | `/teaching-assignments` | Create assignment |
| GET | `/teaching-assignments/{id}` | Specific assignment |
| DELETE | `/teaching-assignments/{id}` | Delete assignment |
| GET | `/professors/{id}/assignments` | Professor workload |
| GET | `/module-elements/{id}/assignments` | Module coverage |
| GET | `/teaching-assignments/unassigned` | Missing assignments |
| GET | `/teaching-assignments/available-professors` | Available professors |
| GET | `/teaching-assignments/cost-summary` | Cost summary |

## Ready to Start!

Your teaching assignment system is fully operational. Start by finding unassigned module elements and matching them with available professors! 🚀
