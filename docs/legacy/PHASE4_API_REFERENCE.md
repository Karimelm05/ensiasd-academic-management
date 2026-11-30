# PHASE 4: Teaching Assignments API Reference

## Overview
The Teaching Assignments API allows administrators to assign professors to module elements (cours, TD, TP sessions) with automatic workload validation and cost calculation.

**Base URL:** `http://localhost:5000`

## Endpoints

### 1. Get All Teaching Assignments

**GET** `/teaching-assignments`

Retrieves all teaching assignments with complete details.

#### Response
```json
[
  {
    "id": 1,
    "module_element_id": 3,
    "module_element_name": "Data Structures - Theory",
    "professor_id": 1,
    "professor_name": "Dr. Ahmed Benali",
    "professor_type": "Professeur Assistant",
    "subject_type": "cours",
    "hours": 2,
    "weighted_hours": 2.0,
    "cost": 300.0
  }
]
```

#### Status Codes
- `200 OK` - Success
- `500 Internal Server Error` - Server error

---

### 2. Create Teaching Assignment

**POST** `/teaching-assignments`

Creates a new teaching assignment with validation of workload constraints.

#### Request Body
```json
{
  "professor_id": 1,
  "module_element_id": 3,
  "type": "cours"
}
```

#### Parameters
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| professor_id | integer | Yes | ID of the professor |
| module_element_id | integer | Yes | ID of the module element |
| type | string | Yes | Subject type: "cours", "td", or "tp" |

#### Success Response (201)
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

#### Error Responses

**400 Bad Request** - Missing required fields
```json
{
  "error": "module_element_id, professor_id, and type are required"
}
```

**400 Bad Request** - Invalid subject type
```json
{
  "error": "type must be cours, td, or tp"
}
```

**400 Bad Request** - No hours defined
```json
{
  "error": "Module element has no cours hours defined"
}
```

**400 Bad Request** - Duplicate assignment
```json
{
  "error": "This assignment already exists for this professor and subject type"
}
```

**400 Bad Request** - Exceeds workload limit
```json
{
  "error": "Cannot assign - would exceed professor type hour limit",
  "professor_type": "Professeur Assistant",
  "max_hours": 10.0,
  "current_weighted_hours": 9.5,
  "assignment_weighted_hours": 2.0,
  "would_be_total": 11.5,
  "current_assignments": [...]
}
```

**404 Not Found** - Professor not found
```json
{
  "error": "Professor not found"
}
```

**404 Not Found** - Module element not found
```json
{
  "error": "Module element not found"
}
```

---

### 3. Get Teaching Assignment by ID

**GET** `/teaching-assignments/{id}`

Retrieves detailed information for a specific teaching assignment.

#### Path Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| id | integer | Assignment ID |

#### Response (200)
```json
{
  "id": 15,
  "module_element_id": 3,
  "module_element_name": "Data Structures - Theory",
  "professor_id": 1,
  "professor_name": "Dr. Ahmed Benali",
  "professor_type": "Professeur Assistant",
  "subject_type": "cours",
  "hours": 2,
  "weighted_hours": 2.0,
  "cost": 300.0
}
```

#### Status Codes
- `200 OK` - Success
- `404 Not Found` - Assignment not found
- `500 Internal Server Error` - Server error

---

### 4. Delete Teaching Assignment

**DELETE** `/teaching-assignments/{id}`

Deletes a teaching assignment and updates professor's workload.

#### Path Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| id | integer | Assignment ID |

#### Response (200)
```json
{
  "message": "Teaching assignment deleted successfully",
  "removed_weighted_hours": 2.0,
  "professor_remaining_hours": 7.5
}
```

#### Status Codes
- `200 OK` - Success
- `404 Not Found` - Assignment not found
- `500 Internal Server Error` - Server error

---

### 5. Get Professor Assignments (Workload)

**GET** `/professors/{professor_id}/assignments`

Retrieves complete workload information for a professor including all assignments, hours breakdown, and cost.

#### Path Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| professor_id | integer | Professor ID |

#### Response (200)
```json
{
  "professor_id": 1,
  "professor_name": "Dr. Ahmed Benali",
  "professor_type": "Professeur Assistant",
  "max_hours": 10.0,
  "is_vacataire": true,
  "hourly_cost": 150.0,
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
  "assignments": [
    {
      "id": 15,
      "module_element_name": "Data Structures - Theory",
      "subject_type": "cours",
      "hours": 2,
      "weighted_hours": 2.0,
      "cost": 300.0
    }
  ]
}
```

#### Status Codes
- `200 OK` - Success
- `400 Bad Request` - Professor has no type assigned
- `404 Not Found` - Professor not found
- `500 Internal Server Error` - Server error

---

### 6. Get Module Element Assignments

**GET** `/module-elements/{module_element_id}/assignments`

Retrieves all professor assignments for a specific module element with coverage summary.

#### Path Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| module_element_id | integer | Module element ID |

#### Response (200)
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
      "professor_id": 1,
      "professor_name": "Dr. Ahmed Benali",
      "professor_type": "Professeur Assistant",
      "subject_type": "cours",
      "hours": 2,
      "weighted_hours": 2.0,
      "cost": 300.0
    }
  ],
  "coverage": {
    "cours_assigned": true,
    "td_assigned": false,
    "tp_assigned": false
  }
}
```

#### Status Codes
- `200 OK` - Success
- `404 Not Found` - Module element not found
- `500 Internal Server Error` - Server error

---

### 7. Get Unassigned Module Elements

**GET** `/teaching-assignments/unassigned`

Retrieves module elements that are missing professor assignments for one or more subject types, sorted by priority.

#### Response (200)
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
      "missing_assignments": ["td", "tp"],
      "priority_level": 1
    }
  ]
}
```

#### Status Codes
- `200 OK` - Success
- `500 Internal Server Error` - Server error

---

### 8. Get Available Professors

**GET** `/teaching-assignments/available-professors`

Retrieves professors who have remaining capacity for more teaching assignments, with optional filters.

#### Query Parameters
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| type | string | No | Filter by subject type: "cours", "td", or "tp" |
| hours | float | No | Required hours for the assignment |

#### Examples
```
GET /teaching-assignments/available-professors
GET /teaching-assignments/available-professors?type=cours
GET /teaching-assignments/available-professors?type=td&hours=3
```

#### Response (200)
```json
{
  "count": 8,
  "available_professors": [
    {
      "professor_id": 2,
      "professor_name": "Dr. Fatima Zahra",
      "professor_type": "Professeur Titulaire",
      "max_hours": 15.0,
      "current_hours": 6.0,
      "remaining_hours": 9.0,
      "utilization_percentage": 40.0,
      "is_vacataire": false,
      "hourly_cost": 0
    },
    {
      "professor_id": 1,
      "professor_name": "Dr. Ahmed Benali",
      "professor_type": "Professeur Assistant",
      "max_hours": 10.0,
      "current_hours": 9.5,
      "remaining_hours": 0.5,
      "utilization_percentage": 95.0,
      "is_vacataire": true,
      "hourly_cost": 150.0
    }
  ]
}
```

#### Status Codes
- `200 OK` - Success
- `500 Internal Server Error` - Server error

---

### 9. Get Teaching Cost Summary

**GET** `/teaching-assignments/cost-summary`

Retrieves aggregated cost summary for all vacataire (hourly-paid) professors.

#### Response (200)
```json
{
  "total_cost": 4275.0,
  "professors": [
    {
      "professor_id": 1,
      "professor_name": "Dr. Ahmed Benali",
      "professor_type": "Vacataire",
      "total_weighted_hours": 9.5,
      "hourly_cost": 150.0,
      "total_cost": 1425.0
    },
    {
      "professor_id": 3,
      "professor_name": "Dr. Youssef Alami",
      "professor_type": "Vacataire",
      "total_weighted_hours": 19.0,
      "hourly_cost": 150.0,
      "total_cost": 2850.0
    }
  ],
  "count": 2
}
```

#### Status Codes
- `200 OK` - Success
- `500 Internal Server Error` - Server error

---

## Data Models

### Teaching Assignment
```typescript
{
  id: number
  module_element_id: number
  module_element_name: string
  professor_id: number
  professor_name: string
  professor_type: string
  subject_type: "cours" | "td" | "tp"
  hours: number
  weighted_hours: number
  cost: number
}
```

### Professor Workload
```typescript
{
  professor_id: number
  professor_name: string
  professor_type: string
  max_hours: number
  is_vacataire: boolean
  hourly_cost: number
  total_weighted_hours: number
  remaining_hours: number
  utilization_percentage: number
  breakdown: {
    cours_hours: number
    cours_weighted: number
    td_hours: number
    td_weighted: number
    tp_hours: number
    tp_weighted: number
  }
  total_cost: number
  assignments: Assignment[]
}
```

## Workload Calculation

### Weighted Hours Formula
```
weighted_hours = actual_hours × subject_type_weight
```

### Subject Type Weights (from ProfessorType)
- **cours_hours_weight**: Default 1.0
- **td_hours_weight**: Default 1.5
- **tp_hours_weight**: Default 1.0

### Example
```
Professor: Professeur Assistant (max_hours: 10)

Assignments:
- Data Structures Cours: 2h × 1.0 = 2.0h weighted
- Algorithms TD: 3h × 1.5 = 4.5h weighted
- Programming TP: 3h × 1.0 = 3.0h weighted

Total: 2.0 + 4.5 + 3.0 = 9.5h weighted ✓ (< 10h limit)
```

### Cost Calculation (Vacataire Only)
```
cost = weighted_hours × hourly_cost
```

Example: `9.5h × 150 MAD/h = 1,425 MAD`

## Validation Rules

The API enforces the following rules:

1. **Professor must exist** in the database
2. **Module element must exist** in the database
3. **Professor must have a professor type** assigned
4. **Subject type** must be one of: "cours", "td", "tp"
5. **Module element must have hours** defined for the specified subject type
6. **No duplicate assignments** for same professor + module element + subject type
7. **Total weighted hours** must not exceed professor type's max_hours limit

## Error Handling

All endpoints return consistent error responses:

```json
{
  "error": "Error message describing what went wrong"
}
```

Additional fields may be included for validation errors (e.g., workload limit exceeded).

## Rate Limiting

Currently no rate limiting is implemented. This may be added in future versions.

## Authentication

Currently no authentication is required. In production, these endpoints should be restricted to authenticated administrators only.

## Examples

### Complete Assignment Workflow

```bash
# 1. Find what needs to be assigned
curl http://localhost:5000/teaching-assignments/unassigned

# 2. Find available professors for cours (2 hours)
curl "http://localhost:5000/teaching-assignments/available-professors?type=cours&hours=2"

# 3. Create the assignment
curl -X POST http://localhost:5000/teaching-assignments \
  -H "Content-Type: application/json" \
  -d '{
    "professor_id": 1,
    "module_element_id": 3,
    "type": "cours"
  }'

# 4. Verify the assignment was created
curl http://localhost:5000/professors/1/assignments

# 5. Check module element coverage
curl http://localhost:5000/module-elements/3/assignments

# 6. Get cost summary
curl http://localhost:5000/teaching-assignments/cost-summary
```

## Support

For issues or questions, refer to:
- `PHASE4_IMPLEMENTATION_SUMMARY.md` - Detailed implementation guide
- `PHASE4_QUICK_START.md` - Quick start guide with examples
- `test_phase4.py` - Comprehensive test suite

---

**Version:** 1.0.0  
**Last Updated:** December 13, 2025  
**Phase:** 4 - Teaching Assignments
