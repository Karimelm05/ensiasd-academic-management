# PHASE 4: Teaching Assignments - Workflow Diagram

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    PHASE 4: TEACHING ASSIGNMENTS                │
│                     (Professor → Module Element)                │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                         ADMIN INTERFACE                         │
├─────────────────────────────────────────────────────────────────┤
│  🔍 Find Unassigned   |   👨‍🏫 Find Available   |   📊 View Costs │
│   Module Elements     |      Professors        |    & Workload   │
└──────────┬────────────────────┬────────────────────┬────────────┘
           │                    │                    │
           ▼                    ▼                    ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ GET /unassigned  │  │ GET /available-  │  │ GET /cost-       │
│                  │  │     professors   │  │     summary      │
└──────────────────┘  └──────────────────┘  └──────────────────┘
           │                    │                    │
           └────────────────────┴────────────────────┘
                              │
                              ▼
                   ┌─────────────────────┐
                   │  CREATE ASSIGNMENT  │
                   │                     │
                   │ POST /teaching-     │
                   │      assignments    │
                   └──────────┬──────────┘
                              │
                              ▼
          ┌───────────────────────────────────────┐
          │       VALIDATION PIPELINE             │
          ├───────────────────────────────────────┤
          │ 1. ✓ Professor exists?               │
          │ 2. ✓ Module element exists?          │
          │ 3. ✓ Professor has type?             │
          │ 4. ✓ Valid subject type?             │
          │ 5. ✓ Hours defined?                  │
          │ 6. ✓ Not duplicate?                  │
          │ 7. ✓ Within workload limit? ⭐       │
          └──────────┬────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
        ▼ YES                     ▼ NO
┌───────────────┐         ┌──────────────┐
│ CREATE RECORD │         │ RETURN ERROR │
│               │         │   400/404    │
│ Update:       │         └──────────────┘
│ - Assignment  │
│ - Workload    │
└───────┬───────┘
        │
        ▼
┌───────────────────────┐
│   RETURN SUCCESS      │
│   201 Created         │
│                       │
│ - Assignment details  │
│ - Updated workload    │
│ - Remaining capacity  │
└───────────────────────┘
```

## Workload Calculation Flow

```
┌────────────────────────────────────────────────────────────┐
│              WORKLOAD CALCULATION ENGINE                   │
└────────────────────────────────────────────────────────────┘

PROFESSOR: Dr. Ahmed Benali
TYPE: Professeur Assistant (Max: 10h)

┌──────────────────────────────────────────────────────────┐
│                    ASSIGNMENTS                           │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Assignment 1: Data Structures Cours                    │
│  ├─ Hours: 2h                                           │
│  ├─ Weight: 1.0 (cours weight)                          │
│  └─ Weighted: 2h × 1.0 = 2.0h                           │
│                                                          │
│  Assignment 2: Algorithms TD                            │
│  ├─ Hours: 3h                                           │
│  ├─ Weight: 1.5 (TD weight)                             │
│  └─ Weighted: 3h × 1.5 = 4.5h                           │
│                                                          │
│  Assignment 3: Programming TP                           │
│  ├─ Hours: 3h                                           │
│  ├─ Weight: 1.0 (TP weight)                             │
│  └─ Weighted: 3h × 1.0 = 3.0h                           │
│                                                          │
└──────────────────────────────────────────────────────────┘
                          │
                          ▼
          ┌───────────────────────────────┐
          │    CALCULATE TOTALS           │
          ├───────────────────────────────┤
          │  Total Weighted:              │
          │    2.0 + 4.5 + 3.0 = 9.5h     │
          │                               │
          │  Remaining:                   │
          │    10.0 - 9.5 = 0.5h          │
          │                               │
          │  Utilization:                 │
          │    9.5 / 10.0 = 95%           │
          └───────────────┬───────────────┘
                          │
                          ▼
          ┌───────────────────────────────┐
          │    COST CALCULATION           │
          │    (if vacataire)             │
          ├───────────────────────────────┤
          │  Hourly Rate: 150 MAD/h       │
          │  Total Hours: 9.5h            │
          │                               │
          │  Cost: 9.5 × 150 = 1,425 MAD  │
          └───────────────────────────────┘
```

## Assignment Creation Decision Tree

```
                    ┌───────────────┐
                    │ CREATE        │
                    │ ASSIGNMENT    │
                    └───────┬───────┘
                            │
                            ▼
                    ┌───────────────┐
                    │ Professor     │
                    │ exists?       │
                    └───┬───────┬───┘
                        │       │
                    NO  │       │  YES
                        ▼       ▼
                    ┌─────┐   ┌───────────────┐
                    │ 404 │   │ Module elem   │
                    └─────┘   │ exists?       │
                              └───┬───────┬───┘
                                  │       │
                              NO  │       │  YES
                                  ▼       ▼
                              ┌─────┐   ┌───────────────┐
                              │ 404 │   │ Prof has      │
                              └─────┘   │ type?         │
                                        └───┬───────┬───┘
                                            │       │
                                        NO  │       │  YES
                                            ▼       ▼
                                        ┌─────┐   ┌───────────────┐
                                        │ 400 │   │ Valid subject │
                                        └─────┘   │ type?         │
                                                  └───┬───────┬───┘
                                                      │       │
                                                  NO  │       │  YES
                                                      ▼       ▼
                                                  ┌─────┐   ┌───────────────┐
                                                  │ 400 │   │ Hours         │
                                                  └─────┘   │ defined?      │
                                                            └───┬───────┬───┘
                                                                │       │
                                                            NO  │       │  YES
                                                                ▼       ▼
                                                            ┌─────┐   ┌───────────────┐
                                                            │ 400 │   │ Already       │
                                                            └─────┘   │ assigned?     │
                                                                      └───┬───────┬───┘
                                                                          │       │
                                                                      YES │       │  NO
                                                                          ▼       ▼
                                                                      ┌─────┐   ┌───────────────┐
                                                                      │ 400 │   │ Within        │
                                                                      └─────┘   │ limit?        │
                                                                                └───┬───────┬───┘
                                                                                    │       │
                                                                                NO  │       │  YES
                                                                                    ▼       ▼
                                                                                ┌─────┐   ┌─────┐
                                                                                │ 400 │   │ 201 │
                                                                                │ +   │   │ ✓   │
                                                                                │ details  └─────┘
                                                                                └─────┘
```

## Complete Workflow: From Unassigned to Scheduled

```
┌─────────────────────────────────────────────────────────────────────┐
│                    PHASE 4 IN THE BIG PICTURE                       │
└─────────────────────────────────────────────────────────────────────┘

PHASE 3: MODULE STRUCTURE
┌──────────────────────────┐
│ Module: Data Structures  │
│ ├─ Element: Theory       │
│ │  ├─ Cours: 2h          │
│ │  ├─ TD: 3h             │ ◄── What needs to be taught
│ │  └─ TP: 3h             │
└──────────────────────────┘
           │
           ▼
PHASE 4: TEACHING ASSIGNMENTS ⭐ YOU ARE HERE
┌──────────────────────────────────────────────┐
│ Assign professors to teach each component:  │
│                                              │
│ ✓ Cours (2h) → Dr. Benali                  │
│ ✓ TD (3h)    → Dr. Zahra                   │
│ ✓ TP (3h)    → Dr. Alami                   │
│                                              │
│ Validates:                                   │
│ • Dr. Benali: 9.5h → Can take 2h? ✓         │
│ • Dr. Zahra: 6.0h → Can take 4.5h? ✓        │
│ • Dr. Alami: 15h → Can take 3h? ✓           │
└──────────────────────────────────────────────┘
           │
           ▼
PHASE 5: TIMETABLE GENERATION (Next)
┌──────────────────────────────────────────────┐
│ Schedule specific times:                     │
│                                              │
│ Monday 8:00-10:00 → Dr. Benali (Cours)      │
│ Tuesday 10:00-13:00 → Dr. Zahra (TD)        │
│ Wednesday 14:00-17:00 → Dr. Alami (TP)      │
└──────────────────────────────────────────────┘
```

## Data Model Relationships

```
┌─────────────────┐
│  ProfessorType  │
│                 │
│ - max_hours     │
│ - cours_weight  │◄───────┐
│ - td_weight     │        │
│ - tp_weight     │        │
│ - hourly_cost   │        │
└─────────────────┘        │
                           │
                           │
┌─────────────────┐        │
│   Professor     │        │
│                 │        │
│ - name          │────────┘
│ - type_id       │
│ - total_hours   │◄───────┐
└────────┬────────┘        │
         │                 │
         │                 │
         │                 │ Updates
         │                 │
         │        ┌────────┴──────────────┐
         │        │ ProfessorModuleElement│
         │        │                       │
         │        │ - professor_id        │
         └────────┤ - module_element_id   │
                  │ - type (cours/td/tp)  │
                  └────────┬──────────────┘
                           │
                           │
                  ┌────────┴────────┐
                  │ ModuleElement   │
                  │                 │
                  │ - cours_hours   │
                  │ - td_hours      │
                  │ - tp_hours      │
                  └─────────────────┘
```

## API Request/Response Flow

```
CLIENT                    SERVER                     DATABASE
  │                         │                            │
  │  POST /teaching-        │                            │
  │  assignments            │                            │
  ├────────────────────────►│                            │
  │                         │                            │
  │                         │  Get Professor             │
  │                         ├───────────────────────────►│
  │                         │◄───────────────────────────┤
  │                         │  (Professor + Type)        │
  │                         │                            │
  │                         │  Get ModuleElement         │
  │                         ├───────────────────────────►│
  │                         │◄───────────────────────────┤
  │                         │  (Hours data)              │
  │                         │                            │
  │                         │  Get Current Assignments   │
  │                         ├───────────────────────────►│
  │                         │◄───────────────────────────┤
  │                         │  (Existing workload)       │
  │                         │                            │
  │                         │ ┌──────────────────────┐   │
  │                         │ │ VALIDATE:            │   │
  │                         │ │ • Calculate weighted │   │
  │                         │ │ • Check limit        │   │
  │                         │ │ • Verify no dup      │   │
  │                         │ └──────────────────────┘   │
  │                         │                            │
  │                         │  Create Assignment         │
  │                         ├───────────────────────────►│
  │                         │                            │
  │                         │  Update Prof Hours         │
  │                         ├───────────────────────────►│
  │                         │◄───────────────────────────┤
  │                         │  Commit                    │
  │                         │                            │
  │  201 Created            │                            │
  │◄────────────────────────┤                            │
  │  {assignment + workload}│                            │
  │                         │                            │
```

## Use Case: Handling Workload Limit

```
SCENARIO: Trying to assign too many hours to a professor

┌────────────────────────────────────────────────────┐
│ Professor: Dr. Benali                              │
│ Type: Professeur Assistant (Max: 10h)              │
│                                                    │
│ CURRENT WORKLOAD:                                  │
│ ├─ Data Structures Cours: 2h × 1.0 = 2.0h         │
│ ├─ Algorithms TD: 3h × 1.5 = 4.5h                 │
│ └─ Programming TP: 3h × 1.0 = 3.0h                │
│                                                    │
│ Total: 9.5h (0.5h remaining)                       │
└────────────────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────┐
│ ATTEMPT: Assign Database TD (3h)                   │
│ Weighted: 3h × 1.5 = 4.5h                          │
└────────────────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────┐
│ VALIDATION:                                        │
│ Current: 9.5h                                      │
│ New: 4.5h                                          │
│ Would be: 9.5 + 4.5 = 14h                          │
│ Limit: 10h                                         │
│                                                    │
│ 14h > 10h ✗ EXCEEDS LIMIT                          │
└────────────────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────┐
│ RESULT: 400 Bad Request                            │
│                                                    │
│ {                                                  │
│   "error": "Cannot assign - would exceed limit",   │
│   "professor_type": "Professeur Assistant",        │
│   "max_hours": 10.0,                               │
│   "current_weighted_hours": 9.5,                   │
│   "assignment_weighted_hours": 4.5,                │
│   "would_be_total": 14.0,                          │
│   "current_assignments": [...]                     │
│ }                                                  │
└────────────────────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────┐
│ SOLUTION OPTIONS:                                  │
│                                                    │
│ 1. Assign to different professor                   │
│ 2. Remove an existing assignment from Dr. Benali   │
│ 3. Change Dr. Benali's type to higher capacity     │
└────────────────────────────────────────────────────┘
```

## Summary

Phase 4 provides:
- ✅ Assignment creation with validation
- ✅ Real-time workload calculation
- ✅ Cost tracking for vacataire professors
- ✅ Discovery of unassigned items
- ✅ Finding available professors
- ✅ Complete assignment management

**Ready for timetable generation in Phase 5!** 🚀
