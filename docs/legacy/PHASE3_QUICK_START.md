# PHASE 3: STUDENT MANAGEMENT - QUICK START GUIDE

## 🚀 Quick Setup

### 1. Apply Database Migration
```bash
cd "C:\Users\u\Downloads\Python Project\backend"
flask db upgrade
```

This will add the new fields to the `students` table:
- `created_by_admin_id`
- `created_at`
- `updated_at`

### 2. Verify Migration
```bash
flask db current
```
Should show: `b2f5c896de1b (head)`

---

## 📝 Basic Usage Examples

### Create Your First Student

**Using curl:**
```bash
curl -X POST http://localhost:5000/api/students \
  -H "Content-Type: application/json" \
  -d "{
    \"first_name\": \"Fatima\",
    \"last_name\": \"El Amrani\",
    \"email\": \"f.elamrani@university.ma\",
    \"major_id\": 1,
    \"created_by_admin_id\": 1
  }"
```

**Using Python:**
```python
import requests

response = requests.post('http://localhost:5000/api/students', json={
    "first_name": "Fatima",
    "last_name": "El Amrani",
    "email": "f.elamrani@university.ma",
    "major_id": 1,
    "created_by_admin_id": 1
})

print(response.json())
```

### Bulk Import Students

**Prepare CSV file (students.csv):**
```csv
first_name,last_name,email,student_number,major_id
Sara,Alaoui,s.alaoui@university.ma,CS2025002,1
Mohamed,Idrissi,m.idrissi@university.ma,CS2025003,1
Zineb,Tazi,z.tazi@university.ma,CS2025004,1
```

**Upload:**
```bash
curl -X POST http://localhost:5000/api/students/bulk \
  -F "file=@students.csv" \
  -F "created_by_admin_id=1" \
  -F "auto_enroll=true"
```

**Or use JSON:**
```python
import requests

response = requests.post('http://localhost:5000/api/students/bulk', json={
    "students": [
        {
            "first_name": "Sara",
            "last_name": "Alaoui",
            "email": "s.alaoui@university.ma",
            "major_id": 1
        },
        {
            "first_name": "Mohamed",
            "last_name": "Idrissi",
            "email": "m.idrissi@university.ma",
            "major_id": 1
        }
    ],
    "created_by_admin_id": 1,
    "auto_enroll": True
})

result = response.json()
print(f"Created: {result['summary']['successful']} students")
print(f"Failed: {result['summary']['failed']} students")
```

---

## 🧪 Testing

### Run Complete Test Suite
```bash
python test_phase3.py
```

### Test Individual Features

**1. Test Single Creation:**
```python
import requests

response = requests.post('http://localhost:5000/api/students', json={
    "first_name": "Test",
    "last_name": "Student",
    "email": "test@university.ma",
    "major_id": 1
})

if response.status_code == 201:
    student = response.json()['student']
    print(f"✓ Created: {student['name']}")
    print(f"  Student Number: {student['student_number']}")
    print(f"  Temporary Password: {student['temporary_password']}")
    print(f"  Enrollments: {student['enrollments_created']}")
```

**2. Test Retrieval:**
```python
# Get all students
students = requests.get('http://localhost:5000/api/students').json()
print(f"Total students: {len(students)}")

# Get specific student
student_id = 1
student = requests.get(f'http://localhost:5000/api/students/{student_id}').json()
print(f"Student: {student['name']}")
print(f"Enrollments: {len(student['enrollments'])}")
```

**3. Test Update:**
```python
response = requests.put('http://localhost:5000/api/students/1', json={
    "email": "new.email@university.ma"
})
print(response.json()['message'])
```

---

## 📊 Understanding Auto-Enrollment

### How It Works

1. **Student Created** → `POST /api/students`
2. **System Retrieves** → All modules for student's major
3. **System Enrolls** → Student in all module elements
4. **Result** → Student can see all courses

### Example Flow

```
Student: Fatima El Amrani
Major: Computer Science - Semester 3

Auto-Enrollment Process:
├─ Module: Programming Fundamentals
│  ├─ Element: OOP → Enrollment Created ✓
│  ├─ Element: Data Structures → Enrollment Created ✓
│  └─ Element: Algorithms → Enrollment Created ✓
│
├─ Module: Mathematics
│  ├─ Element: Linear Algebra → Enrollment Created ✓
│  └─ Element: Calculus → Enrollment Created ✓
│
└─ Module: Computer Architecture
   ├─ Element: Digital Logic → Enrollment Created ✓
   ├─ Element: Assembly → Enrollment Created ✓
   └─ Element: Computer Organization → Enrollment Created ✓

Total Enrollments: 8
```

### Verify Enrollments

```python
student = requests.get('http://localhost:5000/api/students/1').json()

print(f"Student: {student['name']}")
print(f"Major: {student['major']['name']}")
print(f"\nEnrolled Courses:")

for enrollment in student['enrollments']:
    print(f"  • {enrollment['module']} - {enrollment['element']}")
    print(f"    Cours: {enrollment['cours_hours']}h | "
          f"TD: {enrollment['td_hours']}h | "
          f"TP: {enrollment['tp_hours']}h")
```

---

## 🔧 Common Tasks

### Get Students by Major
```python
major_id = 1
response = requests.get(f'http://localhost:5000/api/students/major/{major_id}')
data = response.json()

print(f"Major: {data['major']['name']}")
print(f"Total Students: {data['total_students']}")

for student in data['students']:
    print(f"  - {student['name']} ({student['student_number']})")
```

### Change Student's Major with Re-enrollment
```python
response = requests.put('http://localhost:5000/api/students/1', json={
    "major_id": 2,  # New major
    "re_enroll": True  # Remove old enrollments, create new ones
})

print(response.json()['message'])
```

### Delete Student
```python
response = requests.delete('http://localhost:5000/api/students/1')
print(response.json()['message'])
```

---

## 📋 API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/students` | Create single student |
| POST | `/api/students/bulk` | Bulk import students |
| GET | `/api/students` | Get all students |
| GET | `/api/students/{id}` | Get student details |
| PUT | `/api/students/{id}` | Update student |
| DELETE | `/api/students/{id}` | Delete student |
| GET | `/api/students/major/{major_id}` | Get students by major |

---

## ⚙️ Configuration

### Required Prerequisites

1. **Active Academic Session:**
   - Create via: `POST /api/academic-sessions`
   - Set `is_active: true`

2. **Major/Program:**
   - Create via: `POST /api/majors`
   - Link modules to major

3. **Modules & Elements:**
   - Create modules: `POST /api/modules`
   - Create elements: `POST /api/elements`
   - Link them: `POST /api/module-elements`

### Student Number Format

Auto-generated format: `[MAJOR][YEAR][SEQ]`

**Customize in controller:**
```python
# In student_controller.py
def generate_student_number(major_id=None, year=None):
    # Change format here
    prefix = f"{major_code}{year}"  # e.g., CS2025
    return f"{prefix}{seq_num:03d}"  # e.g., CS2025001
```

---

## 🚨 Troubleshooting

### Issue: Migration Fails
```bash
# Check current version
flask db current

# If stuck, force upgrade
flask db upgrade --sql  # Review SQL first
flask db upgrade

# If errors persist, check database connection
```

### Issue: Student Number Duplicate
```python
# Manually generate unique number
response = requests.post('http://localhost:5000/api/students', json={
    "first_name": "Test",
    "last_name": "Student",
    "email": "test@university.ma",
    "student_number": "CUSTOM2025999",  # Manual number
    "major_id": 1
})
```

### Issue: No Enrollments Created
**Cause:** No module elements for major

**Solution:**
```python
# 1. Verify major has modules
major = requests.get('http://localhost:5000/api/majors/1/modules').json()
print(f"Modules: {len(major['modules'])}")

# 2. Verify modules have elements
module = requests.get('http://localhost:5000/api/modules/1/elements').json()
print(f"Elements: {len(module['elements'])}")

# 3. Create module elements if missing
requests.post('http://localhost:5000/api/module-elements', json={
    "module_id": 1,
    "element_id": 1,
    "cours_hours": 20,
    "td_hours": 15,
    "tp_hours": 20
})
```

---

## 📈 Next Steps

After setting up Phase 3:

1. **Test the system:**
   ```bash
   python test_phase3.py
   ```

2. **Create some students:**
   - Use single creation for testing
   - Use bulk import for production

3. **Verify auto-enrollment:**
   - Check student details endpoint
   - Confirm all courses are assigned

4. **Integrate with frontend:**
   - Student creation forms
   - Student management dashboard
   - Enrollment verification

5. **Set up email service:**
   - Configure SendGrid/AWS SES
   - Update `send_welcome_email()` function
   - Test email delivery

---

## 💡 Tips

1. **Always use auto_enroll:**
   - Saves time
   - Ensures consistency
   - Students see courses immediately

2. **Bulk import best practices:**
   - Test with small batch first
   - Check for duplicate emails
   - Verify major IDs exist

3. **Security:**
   - Store temporary passwords securely
   - Send via secure channel
   - Force password change on first login

4. **Performance:**
   - Batch large imports
   - Use pagination for listings
   - Index student_number field

---

## 📚 Further Reading

- [Full Implementation Summary](PHASE3_IMPLEMENTATION_SUMMARY.md)
- [Complete API Reference](PHASE3_API_REFERENCE.md)
- [Phase 1 & 2 Documentation](README.md)

---

**Status:** ✅ Ready for Production

**Support:** Check test file for examples or review controller code
