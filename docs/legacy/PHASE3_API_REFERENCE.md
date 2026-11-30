# PHASE 3: STUDENT MANAGEMENT API REFERENCE

## Quick API Overview

### Base URL
```
http://localhost:5000/api
```

---

## Student Endpoints

### 1. Create Single Student
```http
POST /students
Content-Type: application/json
```

**Request:**
```json
{
  "first_name": "Fatima",
  "last_name": "El Amrani",
  "email": "f.elamrani@university.ma",
  "student_number": "CS2025001",  // Optional
  "major_id": 1,
  "created_by_admin_id": 1,
  "academic_session_id": 1,       // Optional
  "send_welcome_email": true,     // Optional
  "auto_enroll": true            // Optional
}
```

**Response (201):**
```json
{
  "message": "Student created successfully",
  "student": {
    "id": 1,
    "name": "Fatima El Amrani",
    "student_number": "CS2025001",
    "temporary_password": "aB3$xY7&mN2!",
    "enrollments_created": 8
  }
}
```

---

### 2. Bulk Create Students
```http
POST /students/bulk
Content-Type: application/json
```

**JSON Request:**
```json
{
  "students": [
    {
      "first_name": "Sara",
      "last_name": "Alaoui",
      "email": "s.alaoui@university.ma",
      "major_id": 1
    }
  ],
  "created_by_admin_id": 1,
  "auto_enroll": true
}
```

**CSV Upload:**
```http
POST /students/bulk
Content-Type: multipart/form-data

file: students.csv
created_by_admin_id: 1
auto_enroll: true
```

**CSV Format:**
```csv
first_name,last_name,email,student_number,major_id
Sara,Alaoui,s.alaoui@university.ma,CS2025002,1
```

**Response (201):**
```json
{
  "message": "Bulk import completed. 3 students created.",
  "created_students": [...],
  "errors": [...],
  "summary": {
    "total_rows": 5,
    "successful": 3,
    "failed": 2
  }
}
```

---

### 3. Get All Students
```http
GET /students
```

**Response (200):**
```json
[
  {
    "id": 1,
    "name": "Fatima El Amrani",
    "email": "f.elamrani@university.ma",
    "student_number": "CS2025001",
    "major": {
      "id": 1,
      "name": "Computer Science - Semester 3",
      "semester": 3
    },
    "enrollment_count": 8
  }
]
```

---

### 4. Get Student by ID
```http
GET /students/{student_id}
```

**Response (200):**
```json
{
  "id": 1,
  "name": "Fatima El Amrani",
  "email": "f.elamrani@university.ma",
  "student_number": "CS2025001",
  "major": {
    "id": 1,
    "name": "Computer Science - Semester 3",
    "semester": 3,
    "academic_year": "2024-2025"
  },
  "enrollments": [
    {
      "id": 1,
      "module": "Programming Fundamentals",
      "element": "Object-Oriented Programming",
      "cours_hours": 20,
      "td_hours": 15,
      "tp_hours": 20,
      "status": "active"
    }
  ]
}
```

---

### 5. Update Student
```http
PUT /students/{student_id}
Content-Type: application/json
```

**Request:**
```json
{
  "first_name": "Fatima",
  "last_name": "El Amrani-Updated",
  "email": "f.elamrani.new@university.ma",
  "student_number": "CS2025999",
  "major_id": 2,
  "re_enroll": true  // Re-enroll in new major courses
}
```

**Response (200):**
```json
{
  "message": "Student updated successfully",
  "student": {
    "id": 1,
    "name": "Fatima El Amrani-Updated",
    "email": "f.elamrani.new@university.ma"
  }
}
```

---

### 6. Delete Student
```http
DELETE /students/{student_id}
```

**Response (200):**
```json
{
  "message": "Student deleted successfully"
}
```

---

### 7. Get Students by Major
```http
GET /students/major/{major_id}
```

**Response (200):**
```json
{
  "major": {
    "id": 1,
    "name": "Computer Science - Semester 3",
    "semester": 3
  },
  "total_students": 25,
  "students": [
    {
      "id": 1,
      "name": "Fatima El Amrani",
      "student_number": "CS2025001",
      "enrollment_count": 8
    }
  ]
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "email is required"
}
```

### 404 Not Found
```json
{
  "error": "Student not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Database error message"
}
```

---

## Field Descriptions

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `first_name` | String | Yes | Student's first name |
| `last_name` | String | Yes | Student's last name |
| `email` | String | Yes | Unique email address |
| `student_number` | String | No | Auto-generated if not provided |
| `major_id` | Integer | Yes | ID of the major/program |
| `created_by_admin_id` | Integer | No | Admin who created the record |
| `academic_session_id` | Integer | No | Uses active session if not provided |
| `send_welcome_email` | Boolean | No | Default: true |
| `auto_enroll` | Boolean | No | Default: true |
| `re_enroll` | Boolean | No | Re-enroll when changing major |

---

## Testing Examples

### cURL Examples

**Create Student:**
```bash
curl -X POST http://localhost:5000/api/students \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Fatima",
    "last_name": "El Amrani",
    "email": "f.elamrani@university.ma",
    "major_id": 1
  }'
```

**Get All Students:**
```bash
curl http://localhost:5000/api/students
```

**Get Student by ID:**
```bash
curl http://localhost:5000/api/students/1
```

**Update Student:**
```bash
curl -X PUT http://localhost:5000/api/students/1 \
  -H "Content-Type: application/json" \
  -d '{"email": "new.email@university.ma"}'
```

**Delete Student:**
```bash
curl -X DELETE http://localhost:5000/api/students/1
```

### Python Examples

```python
import requests

BASE_URL = 'http://localhost:5000/api'

# Create student
response = requests.post(f'{BASE_URL}/students', json={
    "first_name": "Fatima",
    "last_name": "El Amrani",
    "email": "f.elamrani@university.ma",
    "major_id": 1
})

# Bulk create
response = requests.post(f'{BASE_URL}/students/bulk', json={
    "students": [
        {"first_name": "Sara", "last_name": "Alaoui", 
         "email": "s.alaoui@university.ma", "major_id": 1}
    ]
})

# Get all students
response = requests.get(f'{BASE_URL}/students')
students = response.json()

# Get specific student
response = requests.get(f'{BASE_URL}/students/1')
student = response.json()

# Update student
response = requests.put(f'{BASE_URL}/students/1', json={
    "email": "new.email@university.ma"
})

# Delete student
response = requests.delete(f'{BASE_URL}/students/1')
```

---

## Auto-Enrollment Details

When `auto_enroll: true`:
1. System finds all modules for the student's major
2. For each module, retrieves all module elements
3. Creates enrollment records with:
   - `student_id`: The new student's ID
   - `module_element_id`: Each module element
   - `academic_session_id`: Active or specified session
   - `status`: "active"

**Example Enrollment Result:**
```json
{
  "enrollments_created": 8,
  "enrollment_details": [
    {
      "module": "Programming Fundamentals",
      "element": "OOP",
      "module_element_id": 1
    }
  ]
}
```

---

## Student Number Format

**Pattern:** `[MAJOR_CODE][YEAR][SEQ]`

**Examples:**
- `CS2025001` - Computer Science, 2025, sequence 1
- `MA2025012` - Mathematics, 2025, sequence 12

**Generation Rules:**
- Major code: First 2 letters of major name
- Year: Current year (4 digits)
- Sequence: 3-digit auto-increment per major/year

---

## Welcome Email

**Email Content (Preview):**
```
Subject: Welcome to University - Your Account Details

Welcome to University, Fatima El Amrani!

Your account has been created:
- Email: f.elamrani@university.ma
- Student Number: CS2025001
- Temporary Password: aB3$xY7&mN2!

Please log in and change your password immediately.
```

**Note:** Currently returns preview. Ready for integration with:
- SendGrid
- AWS SES
- Mailgun
- Other email services

---

## Status Codes

| Code | Meaning | When |
|------|---------|------|
| 200 | OK | Successful GET, PUT, DELETE |
| 201 | Created | Successful POST |
| 400 | Bad Request | Validation error, missing fields |
| 404 | Not Found | Resource doesn't exist |
| 500 | Server Error | Database or server issue |
