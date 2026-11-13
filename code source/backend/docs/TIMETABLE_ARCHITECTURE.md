# Advanced Timetable Generation - System Architecture

## 🏗️ System Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                     TIMETABLE GENERATION PIPELINE                    │
└─────────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │   REQUEST    │  Admin creates generation request
    │   CREATED    │  - Select academic session
    └──────┬───────┘  - Select majors
           │          - Set description
           ↓
    ┌──────────────┐
    │ LOAD DATA    │  Load from database:
    │   PHASE      │  ✓ Modules & Elements
    └──────┬───────┘  ✓ Professor Assignments
           │          ✓ Teacher Availability
           │          ✓ Classrooms
           │          ✓ Enrollments
           ↓
    ┌──────────────┐
    │   PROCESS    │  Process requirements:
    │ REQUIREMENTS │  • Create SessionRequirements
    └──────┬───────┘  • Identify Cours→TD dependencies
           │          • Split TPs into 2 groups
           │          • Build dependency graph
           ↓
    ┌──────────────┐
    │    BUILD     │  Create OR-Tools CP-SAT model:
    │  VARIABLES   │  • (req, day, slot, week, room) → BoolVar
    └──────┬───────┘  • 50,000+ variables for typical semester
           │
           ↓
    ┌──────────────┐
    │     ADD      │  Add constraints:
    │ CONSTRAINTS  │  1. Basic: Session count limits
    └──────┬───────┘  2. Sequencing: Cours → TD
           │          3. Groups: TP alternation
           │          4. Mixing: Cross-module TPs
           │          5. Teachers: No double-booking
           │          6. Rooms: Conflict resolution
           ↓
    ┌──────────────┐
    │   OPTIMIZE   │  Add objective:
    │  OBJECTIVE   │  Maximize sum(all_variables)
    └──────┬───────┘  → Schedule as many sessions as possible
           │
           ↓
    ┌──────────────┐
    │   SOLVE      │  CP-SAT Solver execution:
    │    MODEL     │  • 8 parallel workers
    └──────┬───────┘  • 10-minute timeout
           │          • Search for OPTIMAL solution
           │
           ├─── OPTIMAL ────→ Continue
           │
           ├─── FEASIBLE ───→ Continue (with warning)
           │
           └─── INFEASIBLE ─→ FAIL (report error)
           │
           ↓
    ┌──────────────┐
    │   CREATE     │  Generate database entries:
    │  SCHEDULES   │  For each TRUE variable:
    └──────┬───────┘  • Create Schedule record
           │          • Set date/time/room
           │          • Link to professor & module
           │          • Mark as AI-generated
           ↓
    ┌──────────────┐
    │   DETECT     │  Check for conflicts:
    │  CONFLICTS   │  • Teacher double-booking
    └──────┬───────┘  • Classroom overlap
           │          • Student group clash
           │          • Store in schedule_conflicts
           ↓
    ┌──────────────┐
    │   UPDATE     │  Update request record:
    │   RESULTS    │  • Set status = 'completed'
    └──────┬───────┘  • Set success_rate
           │          • Set total_schedules_created
           │          • Set unresolved_conflicts
           ↓
    ┌──────────────┐
    │   COMPLETE   │  Notify admin
    └──────────────┘  Return results
```

## 🧩 Component Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ADVANCED TIMETABLE GENERATOR                      │
└─────────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────┐
│  AdvancedTimetableGenerator (Main Class)                          │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   TimeSlot      │  │SessionRequirement│  │   Data Models   │ │
│  │   Management    │  │    Tracking      │  │    (ORM)        │ │
│  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤ │
│  │ • Morning slots │  │ • Module info   │  │ • Module        │ │
│  │ • Evening slots │  │ • Professor     │  │ • Professor     │ │
│  │ • Parsing       │  │ • Hours         │  │ • Classroom     │ │
│  │ • Validation    │  │ • Group number  │  │ • Schedule      │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────────┐│
│  │              Constraint Management System                     ││
│  ├──────────────────────────────────────────────────────────────┤│
│  │                                                               ││
│  │  _add_basic_constraints()                                    ││
│  │  └─ Each requirement scheduled correct number of times       ││
│  │                                                               ││
│  │  _add_cours_td_sequencing()                                  ││
│  │  └─ TD only after Cours (same week or later)                 ││
│  │                                                               ││
│  │  _add_tp_group_alternation()                                 ││
│  │  └─ Both groups scheduled together, alternate slots          ││
│  │                                                               ││
│  │  _add_tp_mixing_constraints()                                ││
│  │  └─ Different modules can share periods                      ││
│  │                                                               ││
│  │  _add_teacher_constraints()                                  ││
│  │  └─ No double-booking, respect availability                  ││
│  │                                                               ││
│  │  _add_classroom_constraints()                                ││
│  │  └─ One major per room per slot, distribute on conflict      ││
│  │                                                               ││
│  └──────────────────────────────────────────────────────────────┘│
│                                                                   │
│  ┌──────────────────────────────────────────────────────────────┐│
│  │              OR-Tools CP-SAT Integration                      ││
│  ├──────────────────────────────────────────────────────────────┤│
│  │                                                               ││
│  │  cp_model.CpModel()                                          ││
│  │  └─ Creates constraint programming model                     ││
│  │                                                               ││
│  │  NewBoolVar() for each possible schedule slot                ││
│  │  └─ (requirement, day, slot, week, room) → True/False        ││
│  │                                                               ││
│  │  Add() for each constraint                                   ││
│  │  └─ Enforces rules in the model                              ││
│  │                                                               ││
│  │  Maximize() objective                                        ││
│  │  └─ Sum of all scheduled variables                           ││
│  │                                                               ││
│  │  CpSolver().Solve()                                          ││
│  │  └─ Finds optimal or feasible solution                       ││
│  │                                                               ││
│  └──────────────────────────────────────────────────────────────┘│
│                                                                   │
└───────────────────────────────────────────────────────────────────┘
```

## 🔄 Constraint Interaction Diagram

```
┌────────────────────────────────────────────────────────────────┐
│                      CONSTRAINT NETWORK                         │
└────────────────────────────────────────────────────────────────┘

        ┌──────────────────────────────────────┐
        │      MODULE: M231                    │
        │   Gestion de projet                  │
        └──────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ↓                       ↓
┌──────────────┐        ┌──────────────┐
│ COURS (3h)   │        │  TD (2h)     │
│ Prof. OUASSAM│──────→ │ Prof. OUASSAM│
└──────┬───────┘   ↑    └──────┬───────┘
       │          ⚠️           │
       │      Must follow      │
       │      Cours first      │
       │                       │
       ↓                       ↓
┌──────────────────────────────────────┐
│   TEACHER AVAILABILITY               │
│   Monday: 08:00 - 18:00 ✓           │
│   Wednesday: 08:00 - 18:00 ✓        │
│   Friday: 14:00 - 18:00 ✓           │
└──────────────────────────────────────┘
       │                       │
       ↓                       ↓
┌──────────────────────────────────────┐
│   TIME SLOT ALLOCATION               │
│                                      │
│   Week 1:                            │
│   Mon 08:30-10:15: COURS ✓          │
│   Wed 14:30-16:15: TD ✓             │
│                                      │
│   Week 2:                            │
│   Mon 08:30-10:15: COURS ✓          │
│   Wed 14:30-16:15: TD ✓             │
└──────────────────────────────────────┘
       │
       ↓
┌──────────────────────────────────────┐
│   CLASSROOM ASSIGNMENT               │
│                                      │
│   Salle 8 (Capacity: 40)            │
│   Monday 08:30: M231 Cours ✓        │
│   Monday 10:30: Available           │
│   Wednesday 14:30: M231 TD ✓        │
└──────────────────────────────────────┘


        ┌──────────────────────────────────────┐
        │      MODULE: M236                    │
        │   Développement WEB JEE              │
        └──────────────────────────────────────┘
                    │
                    ↓
        ┌───────────────────────┐
        │    TP (4h)            │
        │   Prof. KARBIL        │
        └───────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ↓                       ↓
┌──────────────┐        ┌──────────────┐
│  GROUP 1     │        │  GROUP 2     │
│  (2h)        │←──────→│  (2h)        │
└──────┬───────┘  ↑     └──────┬───────┘
       │          ⚠️           │
       │     Alternate         │
       │      each week        │
       │                       │
       ↓                       ↓
┌──────────────────────────────────────┐
│   TP PERIOD ALLOCATION               │
│   (Full Morning OR Full Evening)     │
│                                      │
│   Week 1 - Wednesday Morning:        │
│   ├─ 08:30-10:15: Group 1 ✓         │
│   └─ 10:30-12:15: Group 2 ✓         │
│                                      │
│   Week 2 - Wednesday Morning:        │
│   ├─ 08:30-10:15: Group 2 ✓ (swap)  │
│   └─ 10:30-12:15: Group 1 ✓ (swap)  │
└──────────────────────────────────────┘
```

## 📊 Data Flow Diagram

```
┌─────────────┐
│  Database   │
│   Tables    │
└──────┬──────┘
       │
       │ SELECT
       ↓
┌─────────────────────────────────┐
│     Load Phase                  │
├─────────────────────────────────┤
│ • modules                       │
│ • module_elements               │
│ • professor_module_elements     │
│ • professors                    │
│ • professor_availabilities      │
│ • classrooms                    │
│ • enrollments                   │
└────────┬────────────────────────┘
         │
         │ Transform
         ↓
┌─────────────────────────────────┐
│  Session Requirements List      │
├─────────────────────────────────┤
│ [                               │
│   SessionRequirement(           │
│     module='M231',              │
│     type='cours',               │
│     professor='OUASSAM',        │
│     hours=3.0                   │
│   ),                            │
│   SessionRequirement(           │
│     module='M231',              │
│     type='td',                  │
│     professor='OUASSAM',        │
│     hours=2.0                   │
│   ),                            │
│   ...                           │
│ ]                               │
└────────┬────────────────────────┘
         │
         │ Build Model
         ↓
┌─────────────────────────────────┐
│   OR-Tools Variables            │
├─────────────────────────────────┤
│ schedule_vars = {               │
│   (0,1,'08:30-10:15',0,3): Var1,│
│   (0,1,'10:30-12:15',0,3): Var2,│
│   (1,3,'14:30-16:15',0,5): Var3,│
│   ...                           │
│ }                               │
│ + Constraints                   │
│ + Objective                     │
└────────┬────────────────────────┘
         │
         │ Solve
         ↓
┌─────────────────────────────────┐
│      Solution                   │
├─────────────────────────────────┤
│ Var1 = True  ✓                  │
│ Var2 = False ✗                  │
│ Var3 = True  ✓                  │
│ ...                             │
└────────┬────────────────────────┘
         │
         │ Create Schedules
         ↓
┌─────────────────────────────────┐
│   Schedule Records              │
├─────────────────────────────────┤
│ INSERT INTO schedules VALUES    │
│ (date, start_time, end_time,    │
│  professor_id, room_id, ...)    │
│                                 │
│ 912 records created ✓           │
└────────┬────────────────────────┘
         │
         │ Validate
         ↓
┌─────────────────────────────────┐
│  Conflict Detection             │
├─────────────────────────────────┤
│ Check overlaps:                 │
│ • Teacher conflicts: 0          │
│ • Room conflicts: 0             │
│ • Student conflicts: 0          │
│                                 │
│ Total conflicts: 0 ✓            │
└────────┬────────────────────────┘
         │
         │ Return
         ↓
┌─────────────────────────────────┐
│      Final Result               │
├─────────────────────────────────┤
│ {                               │
│   status: 'success',            │
│   schedules_created: 912,       │
│   conflicts: 0,                 │
│   success_rate: 98.5,           │
│   duration: 47.3                │
│ }                               │
└─────────────────────────────────┘
```

## 🎨 Visual Examples

### Example 1: Weekly Schedule Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                    WEEK 1 SCHEDULE                              │
└─────────────────────────────────────────────────────────────────┘

Monday          Tuesday         Wednesday       Thursday        Friday
────────────────────────────────────────────────────────────────────
08:30-10:15     08:30-10:15     08:30-10:15     08:30-10:15    08:30-10:15
M231 Cours      M125 Cours      M236 TP G1      M121 Cours     M123 Cours
Prof. OUASSAM   Prof. TEMGHART  Prof. KARBIL    Prof. KASRI    Prof. BOUDHANE
Salle 8         Amphi 1         Salle 8         Amphi 3        Salle 9

10:30-12:15     10:30-12:15     10:30-12:15     10:30-12:15    10:30-12:15
M231 Cours      M125 Cours      M236 TP G2      M121 TD        M123 TD
Prof. OUASSAM   Prof. TEMGHART  Prof. KARBIL    Prof. KASRI    Prof. BOUDHANE
Salle 8         Salle 9         Salle 8         Salle 3 G1     Salle 2 G1

14:30-16:15     14:30-16:15     14:30-16:15     14:30-16:15    14:30-16:15
M233 Cours      M127 Cours      M237 TP G2      M234 Cours     M235 Cours
Prof. SMIMITE   Prof. SMIRI     Prof. SAAD      Prof. AIT MAIT Prof. LAHSAINI
Salle 8         Salle 9         Salle 5 Gr 2    Salle 8        Salle 8

16:30-18:15     16:30-18:15     16:30-18:15     16:30-18:15    16:30-18:15
M233 TD         M127 TD         M237 TP G1      M234 TD        M235 Cours
Prof. SMIMITE   Prof. SMIRI     Prof. SAAD      Prof. AIT MAIT Prof. LAHSAINI
Salle 5 Gr 2    Salle 4 G2      Salle 5 Gr 1    Salle 3 Gr 2   Salle 8
```

### Example 2: TP Group Alternation

```
┌─────────────────────────────────────────────────────────────────┐
│           M236 TP - GROUP ALTERNATION PATTERN                   │
└─────────────────────────────────────────────────────────────────┘

WEEK 1:
Wednesday Morning
├─ 08:30-10:15: GROUP 1 → Salle 8
└─ 10:30-12:15: GROUP 2 → Salle 8

WEEK 2:
Wednesday Morning
├─ 08:30-10:15: GROUP 2 → Salle 8 (switched)
└─ 10:30-12:15: GROUP 1 → Salle 8 (switched)

WEEK 3:
Wednesday Morning
├─ 08:30-10:15: GROUP 1 → Salle 8 (back to original)
└─ 10:30-12:15: GROUP 2 → Salle 8 (back to original)

...pattern continues
```

### Example 3: Cross-Module TP Mixing

```
┌─────────────────────────────────────────────────────────────────┐
│        WEDNESDAY MORNING - CROSS-MODULE TP MIXING               │
└─────────────────────────────────────────────────────────────────┘

08:30-10:15 (Slot 1):
├─ M236 TP Group 1 → Salle 8 (Prof. KARBIL)
└─ M237 TP Group 2 → Salle 5 Gr 2 (Prof. SAAD)

10:30-12:15 (Slot 2):
├─ M236 TP Group 2 → Salle 8 (Prof. KARBIL) [switched]
└─ M237 TP Group 1 → Salle 5 Gr 1 (Prof. SAAD) [switched]

✓ Both modules use full morning
✓ Groups alternate slots
✓ No conflicts (different rooms)
✓ Efficient lab utilization
```

---

**Last Updated**: December 2025  
**Version**: 2.0
