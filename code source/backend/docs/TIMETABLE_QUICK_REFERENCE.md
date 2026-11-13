# Advanced Timetable Generation - Quick Reference

## 🚀 Quick Start

### Generate a Timetable

```python
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator

# Initialize
generator = AdvancedTimetableGenerator(generation_request_id)

# Generate
result = generator.generate()
```

### Via API

```bash
curl -X POST http://localhost:5000/api/admin/timetable-generation/generate \
  -H "Content-Type: application/json" \
  -d '{
    "academic_session_id": 1,
    "selected_majors": [1, 2, 3],
    "description": "Fall 2025 Timetable"
  }'
```

## 📋 Key Concepts

### Time Slots

| Period | Slot 1 | Break | Slot 2 |
|--------|--------|-------|--------|
| **Morning** | 08:30-10:15 | 15min | 10:30-12:15 |
| **Evening** | 14:30-16:15 | 15min | 16:30-18:15 |

### Session Types

- **Cours (CM)**: Lectures - Single slot (1h45)
- **TD**: Tutorials - Single slot (1h45)  
- **TP**: Practicals - Full period (2 slots = 3h30)

### Rules

1. ✅ **Cours → TD**: TD must follow Cours (same week or later)
2. ✅ **Cours alone**: Cours can exist without TD
3. ❌ **TD alone**: TD cannot exist without Cours
4. ✅ **TP groups**: Automatically split into 2 alternating groups
5. ✅ **TP period**: Takes full morning OR full evening
6. ❌ **TP mixing with CM/TD**: Cannot mix in same period
7. ✅ **TP cross-module**: Different modules can share period

## 🎯 Common Scenarios

### Scenario 1: Module with Cours + TD

```
Module: M231 - Gestion de projet
├─ Cours: 3h (Prof. OUASSAM)
└─ TD: 2h (Prof. OUASSAM)

Generated Schedule:
Week 1:
├─ Monday 08:30-10:15: Cours (Salle 8)
└─ Wednesday 14:30-16:15: TD (Salle 8)

Week 2:
├─ Monday 08:30-10:15: Cours (Salle 8)
└─ Wednesday 14:30-16:15: TD (Salle 8)
...
```

### Scenario 2: Module with TP Only

```
Module: M236 - Dev WEB JEE
└─ TP: 4h (Prof. KARBIL)

Generated Schedule:
Week 1 - Wednesday Morning:
├─ 08:30-10:15: Group 1 (Salle 8)
└─ 10:30-12:15: Group 2 (Salle 8)

Week 2 - Wednesday Morning:
├─ 08:30-10:15: Group 2 (Salle 8) [switched]
└─ 10:30-12:15: Group 1 (Salle 8) [switched]
```

### Scenario 3: Cross-Module TP Mixing

```
M236 TP (Prof. KARBIL) + M237 TP (Prof. SAAD)

Week 1 - Wednesday Morning:
├─ 08:30-10:15:
│   ├─ M236 Group 1 → Salle 8
│   └─ M237 Group 2 → Salle 5 Gr 2
│
└─ 10:30-12:15:
    ├─ M236 Group 2 → Salle 8
    └─ M237 Group 1 → Salle 5 Gr 1

Week 2 - Pattern repeats or alternates
```

## 🔍 Monitoring

### Check Generation Status

```bash
GET /api/admin/timetable-generation/requests/{request_id}
```

```json
{
  "id": 42,
  "status": "completed",
  "total_schedules_created": 912,
  "unresolved_conflicts": 0,
  "success_rate": 98.5,
  "generation_time_seconds": 47.3
}
```

### View Logs

```bash
GET /api/admin/timetable-generation/requests/{request_id}/logs
```

### Detect Conflicts

```bash
POST /api/admin/timetable-generation/{generation_id}/detect-conflicts
```

## ⚙️ Configuration

### Adjust Solver Timeout

```python
# In advanced_timetable_generator.py
solver.parameters.max_time_in_seconds = 600.0  # 10 minutes
```

### Modify Semester Length

```python
# In advanced_timetable_generator.py
self.weeks = 16  # Standard semester
```

### Change Working Days

```python
# In advanced_timetable_generator.py
self.days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
```

## 🐛 Troubleshooting

### Problem: No Solution Found

**Check:**
- Teacher availability
- Classroom count
- Module hour requirements
- Constraints conflicts

**Fix:**
```bash
# Increase timeout
# Add more classrooms
# Relax constraints
```

### Problem: Many Conflicts

**Check:**
- Solution quality (OPTIMAL vs FEASIBLE)
- Constraint violations
- Teacher double-bookings

**Fix:**
```bash
POST /api/admin/timetable-generation/{generation_id}/regenerate
```

### Problem: Slow Generation

**Check:**
- Problem size (modules × weeks × rooms)
- Worker count
- Timeout setting

**Fix:**
```python
# Reduce workers for memory
solver.parameters.num_search_workers = 4

# Stage generation
# Generate per major separately
```

## 📊 Performance Tips

### For Best Results:

1. **Data Quality**
   - Complete teacher availability
   - Accurate module hours
   - Sufficient classrooms

2. **Constraint Balance**
   - Not over-constrained
   - Realistic requirements
   - Flexible scheduling

3. **System Resources**
   - Multi-core CPU (8+ cores)
   - 8GB+ RAM
   - SSD storage

### Optimization Checklist:

- [ ] All teachers have availability set
- [ ] Classrooms >= modules/3
- [ ] Total hours <= available slots
- [ ] No conflicting constraints
- [ ] Database indexed properly

## 🔗 Related Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/admin/timetable-generation/generate` | POST | Start generation |
| `/api/admin/timetable-generation/requests` | GET | List requests |
| `/api/admin/timetable-generation/requests/{id}` | GET | Get request |
| `/api/admin/timetable-generation/{id}/schedules` | GET | Get schedules |
| `/api/admin/timetable-generation/{id}/conflicts` | GET | Get conflicts |
| `/api/admin/timetable-generation/{id}/detect-conflicts` | POST | Re-detect |
| `/api/admin/timetable-generation/{id}/regenerate` | POST | Regenerate |
| `/api/admin/timetable-generation/{id}/delete` | DELETE | Delete |

## 💡 Tips & Tricks

### Tip 1: Prioritize Modules
Set `priority_level` in `module_elements` table:
- 1 = High priority (scheduled first)
- 2 = Medium priority
- 3 = Low priority (flexible)

### Tip 2: Room Preferences
Assign consistent rooms per module for student convenience

### Tip 3: Teacher Preferences  
Set availability windows for preferred teaching times

### Tip 4: TP Lab Requirements
Use classroom `equipment` field to match specialized labs

### Tip 5: Incremental Updates
Instead of full regeneration, manually adjust specific schedules

## 📞 Support

For issues or questions:
- Check logs: `timetable_generation_detail_logs`
- Review conflicts: `schedule_conflicts` table
- Examine model: OR-Tools solver output
- Documentation: `ADVANCED_TIMETABLE_GENERATION.md`

---

**Version**: 2.0  
**Last Updated**: December 2025
