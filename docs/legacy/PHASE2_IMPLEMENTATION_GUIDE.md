# PHASE 2: PROFESSOR MANAGEMENT - IMPLEMENTATION GUIDE

## Overview
Phase 2 implements comprehensive professor management including professor types with hour constraints, professor account creation, and availability management.

## Database Changes

### Modified Models

#### 1. ProfessorType Model
**New/Updated Fields:**
- `name` (String 128, unique, required) - Name of the professor type
- `max_hours` (Integer, required) - Maximum weekly teaching hours
- `tp_hours_weight` (Float, default: 1.0) - Weight for TP (practical) hours
- `cours_hours_weight` (Float, default: 1.0) - Weight for lecture hours
- `td_hours_weight` (Float, default: 1.5) - Weight for TD (tutorial) hours
- `hourly_cost` (Float, default: 0.0) - Cost per hour (MAD)
- `is_vacataire` (Boolean, default: False) - Is part-time/hourly professor
- `description` (Text) - Description of professor type
- `created_by_admin_id` (Foreign Key) - Admin who created this type
- `created_at`, `updated_at` (DateTime) - Timestamps

#### 2. Professor Model
**New Fields:**
- `hiring_date` (Date) - Date when professor was hired
- `total_hours_assigned` (Float, default: 0.0) - Total weighted hours assigned
- `created_by_admin_id` (Foreign Key) - Admin who created this professor
- `created_at`, `updated_at` (DateTime) - Timestamps

#### 3. ProfessorAvailability Model
**Updated Fields:**
- `day_of_week` (String 20) - Day name for recurring availability (Monday, Tuesday, etc.)
- `specific_date` (Date) - Specific date for one-time availability/unavailability
- `start_time` (Time) - Start time of availability window
- `end_time` (Time) - End time of availability window
- `is_available` (Boolean) - Whether professor is available or not
- `reason` (String 256) - Reason for unavailability (e.g., "Conference", "Vacation")
- `created_at`, `updated_at` (DateTime) - Timestamps

## API Endpoints

### Professor Type Management

#### GET /api/v1/professor-types
Get all professor types.

**Response:**
```json
[
  {
    "id": 1,
    "name": "Professeur Assistant",
    "max_hours": 10,
    "tp_hours_weight": 1.0,
    "cours_hours_weight": 1.0,
    "td_hours_weight": 1.5,
    "hourly_cost": 150.0,
    "is_vacataire": true,
    "description": "Part-time assistant professor",
    "created_at": "2025-12-13T10:00:00",
    "updated_at": "2025-12-13T10:00:00"
  }
]
```

#### POST /api/v1/professor-types
Create a new professor type.

**Request:**
```json
{
  "name": "Professeur Assistant",
  "max_hours": 10,
  "tp_hours_weight": 1.0,
  "cours_hours_weight": 1.0,
  "td_hours_weight": 1.5,
  "hourly_cost": 150.0,
  "is_vacataire": true,
  "description": "Part-time assistant professor",
  "created_by_admin_id": 1
}
```

#### GET /api/v1/professor-types/{id}
Get specific professor type details.

#### PUT /api/v1/professor-types/{id}
Update professor type.

#### DELETE /api/v1/professor-types/{id}
Delete professor type (only if no professors assigned).

### Professor Management

#### GET /api/v1/professors
Get all professors with their details.

**Response:**
```json
[
  {
    "id": 1,
    "user_id": 5,
    "name": "Ahmed Benali",
    "email": "a.benali@university.ma",
    "grade": "Professeur Assistant",
    "office": "Building B, Room 305",
    "hiring_date": "2023-09-01",
    "total_hours_assigned": 8.5,
    "professor_type": {
      "id": 1,
      "name": "Professeur Assistant",
      "max_hours": 10,
      "is_vacataire": true,
      "hourly_cost": 150.0
    },
    "created_at": "2025-12-13T10:00:00",
    "updated_at": "2025-12-13T10:00:00"
  }
]
```

#### POST /api/v1/professors
Create a new professor account.

**Request:**
```json
{
  "first_name": "Ahmed",
  "last_name": "Benali",
  "email": "a.benali@university.ma",
  "grade": "Professeur Assistant",
  "office": "Building B, Room 305",
  "hiring_date": "2023-09-01",
  "professor_type_id": 1,
  "created_by_admin_id": 1,
  "send_welcome_email": true
}
```

**Response:**
```json
{
  "message": "Professor created successfully",
  "professor": {
    "id": 1,
    "user_id": 5,
    "name": "Ahmed Benali",
    "email": "a.benali@university.ma",
    "grade": "Professeur Assistant",
    "office": "Building B, Room 305",
    "hiring_date": "2023-09-01",
    "professor_type": {
      "id": 1,
      "name": "Professeur Assistant",
      "max_hours": 10
    },
    "temporary_password": "Xk9$mP2#qL5w"
  },
  "notification": "Welcome email sent"
}
```

#### GET /api/v1/professors/{id}
Get specific professor details.

#### PUT /api/v1/professors/{id}
Update professor information.

**Request:**
```json
{
  "name": "Ahmed Benali",
  "email": "a.benali@university.ma",
  "grade": "Professeur Adjoint",
  "office": "Building A, Room 201",
  "professor_type_id": 2
}
```

#### DELETE /api/v1/professors/{id}
Delete professor (only if no assignments).

#### GET /api/v1/professors/{id}/workload
Get professor's workload summary with weighted hours calculation.

**Response:**
```json
{
  "professor_id": 1,
  "professor_name": "Ahmed Benali",
  "professor_type": "Professeur Assistant",
  "max_hours": 10,
  "breakdown": {
    "cours_hours": 4,
    "cours_weighted": 4.0,
    "td_hours": 3,
    "td_weighted": 4.5,
    "tp_hours": 2,
    "tp_weighted": 2.0
  },
  "total_actual_hours": 9,
  "total_weighted_hours": 10.5,
  "remaining_hours": -0.5,
  "utilization_percentage": 105.0,
  "is_overloaded": true,
  "total_cost": 1575.0,
  "assignments_count": 3
}
```

### Professor Availability Management

#### GET /api/v1/professors/{id}/availabilities
Get all availabilities for a professor (recurring and specific dates).

**Response:**
```json
{
  "professor_id": 1,
  "professor_name": "Ahmed Benali",
  "recurring_weekly": [
    {
      "id": 1,
      "day_of_week": "Monday",
      "start_time": "08:00",
      "end_time": "16:00",
      "is_available": true,
      "reason": null
    },
    {
      "id": 2,
      "day_of_week": "Wednesday",
      "start_time": null,
      "end_time": null,
      "is_available": false,
      "reason": "Research day"
    }
  ],
  "specific_dates": [
    {
      "id": 10,
      "specific_date": "2025-12-15",
      "start_time": null,
      "end_time": null,
      "is_available": false,
      "reason": "Conference"
    }
  ]
}
```

#### POST /api/v1/availabilities
Create availability (supports recurring weekly, specific date, or date range).

**For recurring weekly:**
```json
{
  "professor_id": 1,
  "day_of_week": "Monday",
  "start_time": "08:00",
  "end_time": "16:00",
  "is_available": true
}
```

**For specific date:**
```json
{
  "professor_id": 1,
  "specific_date": "2025-12-15",
  "is_available": false,
  "reason": "Conference"
}
```

**For date range:**
```json
{
  "professor_id": 1,
  "start_date": "2025-12-20",
  "end_date": "2025-12-22",
  "is_available": false,
  "reason": "Vacation"
}
```

#### PUT /api/v1/availabilities/{id}
Update an availability record.

#### DELETE /api/v1/availabilities/{id}
Delete an availability record.

#### POST /api/v1/professors/{id}/weekly-schedule
Set entire weekly schedule at once.

**Request:**
```json
{
  "professor_id": 1,
  "schedule": {
    "Monday": {
      "start_time": "08:00",
      "end_time": "16:00",
      "is_available": true
    },
    "Tuesday": {
      "start_time": "08:00",
      "end_time": "12:00",
      "is_available": true
    },
    "Wednesday": {
      "is_available": false,
      "reason": "Research day"
    },
    "Thursday": {
      "start_time": "14:00",
      "end_time": "18:00",
      "is_available": true
    },
    "Friday": {
      "start_time": "08:00",
      "end_time": "16:00",
      "is_available": true
    }
  }
}
```

## Setup Instructions

### 1. Apply Database Migration

```bash
# Navigate to backend directory
cd backend

# Apply the migration
flask db upgrade

# Or using python directly
python -m flask db upgrade
```

### 2. Seed Default Professor Types

```bash
# Run the seed script
python seed_professor_types.py
```

This will create:
- **Professeur Assistant (Vacataire)**: 10h max, 150 MAD/hour, is_vacataire=true
- **Professeur Permanent (8h)**: 8h max, salaried (0 MAD/hour), is_vacataire=false
- **Professeur Permanent (20h)**: 20h max, salaried (0 MAD/hour), is_vacataire=false

### 3. Test the Implementation

Run the application:
```bash
python run.py
```

Test the endpoints using Postman or curl:

```bash
# Get all professor types
curl http://localhost:5000/api/v1/professor-types

# Create a professor
curl -X POST http://localhost:5000/api/v1/professors \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Ahmed",
    "last_name": "Benali",
    "email": "a.benali@university.ma",
    "grade": "Professeur Assistant",
    "office": "Building B, Room 305",
    "hiring_date": "2023-09-01",
    "professor_type_id": 1,
    "created_by_admin_id": 1
  }'
```

## Key Features

### 1. Professor Type Constraints
- **Weighted Hours System**: Different hour types (TP, TD, Cours) have different weights
  - TP hours: weight 1.0 (10h TP = 10h counted)
  - Cours hours: weight 1.0 (10h cours = 10h counted)
  - TD hours: weight 1.5 (10h TD = 15h counted)
- **Max Hours Enforcement**: Each type has maximum weekly teaching hours
- **Cost Calculation**: Automatic cost calculation for vacataire professors

### 2. Professor Account Management
- **Automatic User Creation**: Creates User and Professor records in one transaction
- **Temporary Password Generation**: Secure random password generated on creation
- **Email Integration Ready**: Prepared for welcome email with credentials
- **Workload Tracking**: Real-time calculation of assigned hours vs. max hours

### 3. Availability Management
- **Recurring Weekly Schedule**: Set regular availability by day of week
- **Specific Date Overrides**: Mark specific dates as available/unavailable
- **Date Range Support**: Mark multiple consecutive dates at once
- **Flexible Time Windows**: Optional start/end times for availability periods
- **Reason Tracking**: Document why professor is unavailable

### 4. Workload Calculation
The workload endpoint calculates:
- Actual hours by type (cours, td, tp)
- Weighted hours by type (applying weights)
- Total weighted hours assigned
- Remaining capacity
- Utilization percentage
- Overload status
- Total cost (for vacataire professors)

## Business Rules

1. **Professor Type Deletion**: Cannot delete if professors are assigned to this type
2. **Professor Deletion**: Cannot delete if professor has assignments
3. **Email Uniqueness**: Each professor must have unique email address
4. **Workload Limits**: System tracks but doesn't enforce max hours (allows overload with warning)
5. **Availability Priority**: Specific date availability overrides recurring weekly schedule

## Integration with Timetable Generator

The AI Timetable Generator will use:
- `max_hours` from professor type to respect workload limits
- `availabilities` to respect professor scheduling constraints
- `tp_hours_weight`, `cours_hours_weight`, `td_hours_weight` for accurate workload calculation
- `is_vacataire` and `hourly_cost` for budget optimization

## Next Steps (Phase 3)

Phase 2 prepares the foundation for:
- Student management and enrollment
- Timetable generation with professor constraints
- Cost optimization for vacataire professors
- Conflict detection based on professor availability
- Workload balancing across professors

## Files Modified/Created

### Models
- `app/models.py` - Updated ProfessorType, Professor, ProfessorAvailability models

### Controllers
- `app/controllers/admin/professor_type_controller.py` - NEW
- `app/controllers/admin/professor_controller.py` - NEW
- `app/controllers/admin/professor_availability_controller.py` - NEW
- `app/controllers/__init__.py` - NEW

### Routes
- `app/routes/api.py` - Added professor management routes

### Migrations
- `migrations/versions/phase2_001_professor_management.py` - NEW

### Seeds
- `seed_professor_types.py` - NEW

### Documentation
- `PHASE2_IMPLEMENTATION_GUIDE.md` - NEW (this file)
