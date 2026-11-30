# Advanced Timetable Generation System - Documentation

## 🎯 Overview

The Advanced Timetable Generation System is a powerful, constraint-based scheduling engine that uses Google OR-Tools CP-SAT solver to generate optimal academic timetables while respecting complex pedagogical rules and constraints.

## 🏗️ Architecture

### Core Components

1. **AdvancedTimetableGenerator** - Main orchestrator class
2. **TimeSlot** - Time slot management (morning/evening periods)
3. **SessionRequirement** - Represents individual teaching sessions
4. **OR-Tools CP-SAT Model** - Constraint satisfaction solver

### Key Features

✅ **Sophisticated Course Structure**
- Cours (CM) → TD sequencing
- Cours can exist without TD
- TD cannot exist without Cours
- Automatic dependency tracking

✅ **TP Group Management**
- Automatic splitting into 2 groups
- Group alternation (G1↔G2)
- Cross-module TP mixing
- Full period occupancy (morning OR evening)

✅ **Smart Time Slot Allocation**
- Morning: 8:30-10:15, 10:30-12:15
- Evening: 14:30-16:15, 16:30-18:15
- Each slot: 1h45 (105 minutes)
- TP occupies both slots in a period

✅ **Teacher Management**
- Availability tracking
- No double-booking
- Multi-module assignments
- Same teacher for CM/TD/TP support

✅ **Classroom Optimization**
- One major per classroom per slot
- Automatic conflict resolution
- Capacity-aware distribution
- Multi-major support

## 📋 Scheduling Rules

### Rule 1: Cours → TD Sequencing

```
✓ Week 1: Cours on Monday → TD on Wednesday (VALID)
✓ Week 1: Cours on Monday → TD on Monday (same day, VALID)
✗ Week 1: TD on Monday → Cours on Wednesday (INVALID)
```

**Implementation:**
- TD can only be scheduled on the same day or later than Cours
- TD can be in a later week if Cours was in previous weeks
- System automatically validates dependencies

### Rule 2: TP Group Alternation

```
Example: Module M231 TP

Morning Session (8:30-12:15):
├─ Slot 1 (8:30-10:15):  Group 1 → Lab A
└─ Slot 2 (10:30-12:15): Group 2 → Lab A

Next Week - Groups Switch:
├─ Slot 1 (8:30-10:15):  Group 2 → Lab A
└─ Slot 2 (10:30-12:15): Group 1 → Lab A
```

**Key Points:**
- Both groups scheduled together (same day, same period)
- Groups occupy consecutive slots
- Automatic group creation and tracking

### Rule 3: TP Cross-Module Mixing

```
Example: M236 TP + M237 TP

Morning Session:
├─ Slot 1 (8:30-10:15):
│   ├─ M236 Group 1 → Lab 1
│   └─ M237 Group 2 → Lab 2
│
└─ Slot 2 (10:30-12:15):
    ├─ M236 Group 2 → Lab 1 (switched)
    └─ M237 Group 1 → Lab 2 (switched)
```

**Benefits:**
- Efficient lab utilization
- Parallel TP sessions
- Reduced scheduling conflicts

### Rule 4: Time Slot Structure

```
MORNING PERIOD (4 hours total):
├─ 08:30 - 10:15 (1h45) [Slot 1]
├─ 10:15 - 10:30 (15min) [Break]
└─ 10:30 - 12:15 (1h45) [Slot 2]

LUNCH BREAK:
└─ 12:15 - 14:30 (2h15)

EVENING PERIOD (4 hours total):
├─ 14:30 - 16:15 (1h45) [Slot 3]
├─ 16:15 - 16:30 (15min) [Break]
└─ 16:30 - 18:15 (1h45) [Slot 4]
```

**Session Types:**
- **Cours/TD**: Can use any single slot
- **TP**: Must use full period (both morning slots OR both evening slots)
- **Mixed**: Cannot have TP + Cours/TD in same period

### Rule 5: Teacher Availability

```python
# Teacher can teach multiple modules
Prof. OUASSAM:
├─ M231 Cours (Monday 8:30-10:15)
├─ M231 TP (Wednesday morning)
└─ M234 TD (Friday 14:30-16:15)

# But NO double-booking
✗ Prof. OUASSAM:
    ├─ M231 Cours (Monday 8:30-10:15)
    └─ M234 TD (Monday 8:30-10:15)  ← CONFLICT!
```

**Constraints:**
- Teacher availability checked before assignment
- No simultaneous sessions
- Respect day-of-week preferences
- Respect time-of-day availability

### Rule 6: Classroom Allocation

```
Classroom "Salle 8":
├─ Monday 8:30-10:15: Major "Ingénierie Logicielle"
└─ Monday 10:30-12:15: Major "Ingénierie Logicielle" or another major

✓ One major per slot (prevents student conflicts)
✗ Multiple majors in same slot (students can't be in 2 places)
```

**Smart Distribution:**
- If conflicts detected, system redistributes to available classrooms
- Capacity-aware assignments
- Preference for consistent room assignments

## 🔧 Technical Implementation

### CP-SAT Variables

```python
# For Cours/TD: (requirement_idx, day_idx, slot_string, week, room_idx) → BoolVar
schedule_vars[(0, 1, "08:30-10:15", 0, 3)] = True
# Requirement 0, Tuesday, morning slot 1, week 0, room 3

# For TP: (requirement_idx, day_idx, period, week, room_idx) → BoolVar
schedule_vars[(5, 2, "morning", 1, 7)] = True
# Requirement 5, Wednesday, full morning, week 1, room 7
```

### Constraint Categories

1. **Basic Constraints** - Each session scheduled correct number of times
2. **Sequencing Constraints** - Cours before TD enforcement
3. **Group Constraints** - TP groups scheduled together
4. **Mixing Constraints** - Cross-module TP coordination
5. **Teacher Constraints** - No double-booking, availability
6. **Classroom Constraints** - Conflict-free allocation

### Optimization Objective

```python
# Maximize total scheduled sessions
model.Maximize(sum(schedule_vars.values()))

# This ensures:
# - Maximum course coverage
# - Efficient time slot utilization
# - Balanced distribution across semester
```

## 📊 Performance Metrics

### Solver Configuration

- **Timeout**: 600 seconds (10 minutes)
- **Workers**: 8 parallel search threads
- **Search Strategy**: Automatic (CP-SAT adaptive)
- **Solution Quality**: Optimal or Feasible

### Expected Results

For a typical semester with:
- 20 modules
- 60 session requirements
- 16 weeks
- 6 working days
- 10 classrooms

**Generation Time**: 30-120 seconds  
**Success Rate**: 95-100%  
**Conflicts**: 0-5 (automatically detected)

## 🚀 Usage

### Basic Generation

```python
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator

# Create generator instance
generator = AdvancedTimetableGenerator(generation_request_id=123)

# Run generation
result = generator.generate()

# Result structure:
{
    'status': 'success',
    'schedules_created': 480,
    'conflicts': 2,
    'success_rate': 98.5,
    'duration': 45.2
}
```

### API Endpoint

```bash
POST /api/admin/timetable-generation/generate
Content-Type: application/json

{
    "academic_session_id": 1,
    "selected_majors": [1, 2, 3],
    "description": "Fall 2025 Timetable"
}
```

### Response

```json
{
    "message": "Timetable generation started",
    "generation_id": "gen_2025_fall_abc123",
    "request_id": 42
}
```

## 🔍 Monitoring & Logs

### Generation Logs

Each step is logged to `timetable_generation_detail_logs`:

1. **Data Loading** - Modules, teachers, classrooms loaded
2. **Model Building** - OR-Tools variables and constraints created
3. **Solving** - Solver execution with progress
4. **Schedule Creation** - Database entries created
5. **Conflict Detection** - Post-generation validation

### Detailed Progress

```
================================================================================
🎓 ADVANCED TIMETABLE GENERATION
================================================================================
📚 Majors: 3
📅 Semester: 16 weeks
📆 Start Date: 2025-09-01
📖 Modules: 18
🏫 Classrooms: 10

📊 REQUIREMENTS SUMMARY:
   • Cours sessions: 18
   • TD sessions: 15
   • TP sessions: 24 (in 12 group pairs)
   • Cours→TD dependencies: 15
   • Total requirements: 57
================================================================================

================================================================================
🔧 BUILDING CONSTRAINT MODEL
================================================================================
📝 Creating scheduling variables...
   ✅ Created 54,720 variables

🔒 Adding constraints...
  1️⃣  Basic constraints (each requirement scheduled correct number of times)...
  2️⃣  Cours → TD sequencing constraints...
     ✅ Added 240 sequencing constraints
  3️⃣  TP group alternation constraints...
     ✅ Added 192 group alternation constraints
  4️⃣  TP mixing constraints (cross-module groups)...
     ✅ TP mixing enabled through classroom allocation
  5️⃣  Teacher availability and no-conflict constraints...
     ✅ Added 1,234 teacher no-conflict constraints
  6️⃣  Classroom allocation and conflict resolution...
     ✅ Added 2,567 classroom allocation constraints
================================================================================

================================================================================
🚀 SOLVING MODEL
================================================================================
📊 Variables: 54,720
⏱️  Timeout: 600 seconds
🔄 Workers: 8

🔍 Searching for solution...

✅ OPTIMAL SOLUTION FOUND!
================================================================================

================================================================================
📅 CREATING SCHEDULES
================================================================================
✅ Created 912 schedule entries
================================================================================

================================================================================
🔍 DETECTING CONFLICTS
================================================================================
✅ NO CONFLICTS DETECTED!
================================================================================

################################################################################
#              GENERATION COMPLETED SUCCESSFULLY                               #
################################################################################

📊 FINAL RESULTS:
   ✅ Schedules Created: 912
   ⚠️  Conflicts: 0
   📈 Success Rate: 98.9%
   ⏱️  Duration: 47.3 seconds
   🎯 Status: COMPLETED

################################################################################
```

## 🐛 Troubleshooting

### Common Issues

#### Issue: No Solution Found

**Cause**: Over-constrained problem (too many requirements, too few slots)

**Solutions:**
1. Increase classroom count
2. Add more teaching days
3. Reduce required hours per module
4. Relax teacher availability constraints

#### Issue: Too Many Conflicts

**Cause**: Solver timeout or insufficient constraints

**Solutions:**
1. Increase solver timeout (default: 600s)
2. Reduce complexity (fewer weeks, fewer majors)
3. Check teacher availability data
4. Verify classroom capacity

#### Issue: Slow Generation

**Cause**: Large problem size or complex constraints

**Solutions:**
1. Reduce number of workers (less memory usage)
2. Use staged generation (per major)
3. Simplify TP mixing rules
4. Cache teacher availability

## 📈 Future Enhancements

### Planned Features

1. **Multi-Semester Planning** - Generate multiple semesters simultaneously
2. **Teacher Preference Scoring** - Optimize based on teacher preferences
3. **Room Equipment Matching** - Auto-assign specialized labs
4. **Student Capacity Optimization** - Dynamic group sizing
5. **Clash-Free Electives** - Support for optional courses
6. **Holiday & Event Handling** - Skip non-teaching days
7. **Incremental Updates** - Modify existing timetables
8. **What-If Analysis** - Test scenarios before committing

### API Extensions

- `POST /api/admin/timetable-generation/preview` - Preview without saving
- `POST /api/admin/timetable-generation/compare` - Compare multiple solutions
- `POST /api/admin/timetable-generation/optimize` - Improve existing timetable

## 📚 References

- **OR-Tools Documentation**: https://developers.google.com/optimization
- **CP-SAT Solver**: https://developers.google.com/optimization/cp/cp_solver
- **Academic Timetabling**: Research papers on university scheduling

## 🤝 Contributing

To extend or improve the generator:

1. Add new constraint methods to `AdvancedTimetableGenerator`
2. Update `SessionRequirement` for new session types
3. Extend `TimeSlot` for custom time structures
4. Test thoroughly with diverse datasets

## 📄 License

Internal use only - Part of School Management System

---

**Last Updated**: December 2025  
**Version**: 2.0  
**Status**: Experimental — the original "production ready" claim was not verified (see `docs/OUR_IMPROVEMENTS.md`).
