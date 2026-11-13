# Phase 1 Workflow Diagram

## Overview Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    PHASE 1: ADMIN SETUP                      │
│                 Initial System Setup by Admin                │
└─────────────────────────────────────────────────────────────┘
                              ▼
        ┌──────────────────────────────────────────┐
        │      1.1 Admin Login & Dashboard         │
        └──────────────────────────────────────────┘
                              ▼
        ┌──────────────────────────────────────────┐
        │   1.2 Academic Infrastructure Setup      │
        └──────────────────────────────────────────┘
                              ▼
        ┌─────────────────┬──────────────┬─────────────┐
        ▼                 ▼              ▼             ▼
   [Sessions]        [Majors]    [Classrooms]    [Modules]
        │                 │              │             │
        │                 │              │             │
        └─────────────────┴──────────────┴─────────────┘
                              ▼
                    [Module-Element Links]
```

## Detailed Workflow

### 1.1 Admin Login & Dashboard

```
┌──────────────┐
│  Admin User  │
└──────┬───────┘
       │
       │ POST /api/v1/admin/login
       │ {email, password}
       ▼
┌──────────────────────┐
│   Verify Credentials │
│   (check_password)   │
└──────┬───────────────┘
       │
       ▼ [Success]
┌──────────────────────┐
│  Return Admin Info   │
│  + Token (future)    │
└──────┬───────────────┘
       │
       │ GET /api/v1/admin/dashboard
       ▼
┌──────────────────────────────────────┐
│         Dashboard Display            │
├──────────────────────────────────────┤
│  ✓ Total Professors: 45              │
│  ✓ Total Students: 320               │
│  ✓ Total Classrooms: 25              │
│  ✓ Active Session: Autumn 2025       │
│  ✓ Timetable Status: 95% Complete    │
│  ✓ Unresolved Conflicts: 3           │
│  ✓ Upcoming Events: 5                │
└──────────────────────────────────────┘
```

### 1.2A Academic Session Creation

```
┌──────────────┐
│    Admin     │
└──────┬───────┘
       │
       │ POST /api/v1/academic-sessions
       │ {name, academic_year, start_date, end_date, is_active}
       ▼
┌──────────────────────┐
│  Validate Dates      │
│  (start < end)       │
└──────┬───────────────┘
       │ [Valid]
       ▼
┌──────────────────────┐
│  Deactivate Others   │
│  (if is_active=true) │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Create Session      │
│  Link to Admin       │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Send Notifications  │
│  To All Users        │
└──────┬───────────────┘
       │
       ▼
    [Success]
```

### 1.2B Major Creation

```
┌──────────────┐
│    Admin     │
└──────┬───────┘
       │
       │ POST /api/v1/majors
       │ {name, description, academic_year, semester, responsible_professor_id}
       ▼
┌──────────────────────┐
│  Verify Professor    │
│  (if provided)       │
└──────┬───────────────┘
       │ [Valid]
       ▼
┌──────────────────────┐
│  Create Major        │
│  Link to Admin       │
│  Link to Professor   │
└──────┬───────────────┘
       │
       ▼
    [Success]
    
    ┌────────────────┐
    │  Major Created │
    ├────────────────┤
    │  Can now:      │
    │  ✓ Add Modules │
    │  ✓ Add Students│
    └────────────────┘
```

### 1.2C Classroom Creation

```
┌──────────────┐
│    Admin     │
└──────┬───────┘
       │
       │ POST /api/v1/classrooms
       │ {name, capacity, building, equipment}
       ▼
┌──────────────────────┐
│  Check Uniqueness    │
│  (name must be       │
│   unique)            │
└──────┬───────────────┘
       │ [Unique]
       ▼
┌──────────────────────┐
│  Create Classroom    │
│  Link to Admin       │
└──────┬───────────────┘
       │
       ▼
    [Success]
    
    ┌────────────────┐
    │ Classroom Ready│
    ├────────────────┤
    │  Available for:│
    │  ✓ Scheduling  │
    │  ✓ Events      │
    └────────────────┘
```

### 1.2D Module & Element Creation

```
Step 1: Create Module
┌──────────────┐
│    Admin     │
└──────┬───────┘
       │
       │ POST /api/v1/modules
       │ {code, name, description, credits, major_id}
       ▼
┌──────────────────────┐
│  Verify Major Exists │
└──────┬───────────────┘
       │ [Valid]
       ▼
┌──────────────────────┐
│  Check Code Unique   │
└──────┬───────────────┘
       │ [Unique]
       ▼
┌──────────────────────┐
│  Create Module       │
│  Link to Major       │
│  Link to Admin       │
└──────┬───────────────┘
       │
       ▼
    [Success]

Step 2: Create Element
┌──────────────┐
│    Admin     │
└──────┬───────┘
       │
       │ POST /api/v1/elements
       │ {code, name, description}
       ▼
┌──────────────────────┐
│  Check Code Unique   │
└──────┬───────────────┘
       │ [Unique]
       ▼
┌──────────────────────┐
│  Create Element      │
│  (Reusable)          │
└──────┬───────────────┘
       │
       ▼
    [Success]
```

### 1.2E Link Module to Element

```
┌──────────────┐
│    Admin     │
└──────┬───────┘
       │
       │ POST /api/v1/module-elements
       │ {module_id, element_id, cours_hours, td_hours, tp_hours,
       │  priority_level, preferred_time_slot}
       ▼
┌──────────────────────┐
│  Verify Module &     │
│  Element Exist       │
└──────┬───────────────┘
       │ [Valid]
       ▼
┌──────────────────────┐
│  Check Not Duplicate │
└──────┬───────────────┘
       │ [Unique]
       ▼
┌──────────────────────┐
│  Validate Priority   │
│  (1-5)               │
└──────┬───────────────┘
       │ [Valid]
       ▼
┌──────────────────────┐
│  Create Link         │
│  Set Teaching Hours  │
└──────┬───────────────┘
       │
       ▼
    [Success]
    
    ┌────────────────────────┐
    │  Teaching Structure    │
    ├────────────────────────┤
    │  Cours:   30h          │
    │  TD:      20h          │
    │  TP:      20h          │
    │  Total:   70h          │
    │  Priority: 4 (High)    │
    │  Time: Morning         │
    └────────────────────────┘
```

## Complete Setup Sequence

```
1. Admin Login
   ↓
2. Create Academic Session (e.g., "Autumn 2025")
   ↓
3. Create Majors (e.g., "Computer Science")
   ↓
4. Assign Responsible Professor to Major (optional)
   ↓
5. Create Classrooms (e.g., "Amphi A", "Lab 101")
   ↓
6. Create Modules for Each Major (e.g., "Data Structures")
   ↓
7. Create Elements (e.g., "Data Structures Theory")
   ↓
8. Link Modules to Elements with Teaching Hours
   ↓
9. System Ready for Phase 2 (Professor Assignment)
```

## Data Flow Diagram

```
┌─────────┐
│  Admin  │
└────┬────┘
     │
     ├──► Academic Session ──────────────┐
     │                                    │
     ├──► Major ────────► Module ────────┼──► Module-Element ◄──── Element
     │        │             │             │          │
     │        │             │             │          │
     │        └─► Students  │             │          └──► Professor Assignment
     │                      │             │                (Phase 2)
     ├──► Classroom ────────┼─────────────┘
     │                      │
     │                      └──► Schedule
     │                            (Phase 4)
     │
     └──► Professor Types
              │
              └──► Professors
                    (Phase 2)
```

## Priority Levels Impact

```
Priority Level 1 (Very Low)
  └─► Scheduled last
  
Priority Level 2 (Low)
  └─► Low priority in scheduling
  
Priority Level 3 (Medium) [DEFAULT]
  └─► Standard scheduling priority
  
Priority Level 4 (High)
  └─► Prioritized in scheduling
  
Priority Level 5 (Very High)
  └─► Scheduled first
      └─► Gets best time slots
          └─► Gets preferred classrooms
```

## Time Slot Preferences

```
┌──────────────────────────────────────────────┐
│            Daily Schedule                     │
├──────────────────────────────────────────────┤
│  08:00 - 12:00  │  Morning   │  Preferred    │
│  12:00 - 17:00  │  Afternoon │  Standard     │
│  17:00 - 21:00  │  Evening   │  If needed    │
│  Any            │  Any       │  No preference│
└──────────────────────────────────────────────┘
```

## Deletion Constraints

```
Can Delete?
    │
    ├─► Academic Session?
    │     └─► Only if NO enrollments
    │
    ├─► Major?
    │     └─► Only if NO students AND NO modules
    │
    ├─► Classroom?
    │     └─► Only if NO schedules AND NO event schedules
    │
    ├─► Module?
    │     └─► Only if NO module_elements
    │
    ├─► Element?
    │     └─► Only if NOT used in any module_elements
    │
    └─► Module-Element?
          └─► Only if NO professor assignments AND NO enrollments
```

## Success Indicators

```
✓ Phase 1 Complete When:
  ├─► Admin can login
  ├─► Dashboard shows data
  ├─► Academic session active
  ├─► At least 1 major created
  ├─► At least 3 classrooms created
  ├─► Modules created for majors
  ├─► Elements created
  └─► Module-Element links established
      └─► Ready for Phase 2 (Professor Management)
```
