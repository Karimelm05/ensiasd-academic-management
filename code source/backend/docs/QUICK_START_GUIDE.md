# Quick Start Guide - Admin Phase 1

This guide will help you get the Admin Phase 1 implementation up and running.

## Prerequisites

- Python 3.8+
- MySQL Server running
- Virtual environment (recommended)

## Installation Steps

### 1. Install Dependencies

```bash
cd "C:\Users\u\Downloads\Python Project\backend"
pip install -r requirements.txt
```

### 2. Configure Database

Create a `.env` file in the backend directory:

```env
SECRET_KEY=your-secret-key-here
DEV_DATABASE_URL=mysql+mysqlconnector://root:password@localhost/scheduler_dev
```

Replace `root:password` with your MySQL credentials.

### 3. Create Database

```bash
mysql -u root -p
```

```sql
CREATE DATABASE scheduler_dev;
EXIT;
```

### 4. Run Migrations

```bash
# Initialize migrations (if not already done)
flask db init

# Generate migration for Phase 1 changes
flask db migrate -m "Phase 1: Admin tracking and updated fields"

# Apply migrations
flask db upgrade
```

### 5. Seed Sample Data (Optional)

```bash
python seed_admin_data.py
```

This creates:
- 1 Admin user: `admin@university.edu` / `admin123`
- 3 Professors
- 3 Students
- 1 Academic session
- 3 Majors
- 5 Classrooms
- 4 Modules
- 5 Elements
- 4 Module-Element associations

### 6. Run Tests

```bash
python test_phase1.py
```

### 7. Start the Server

```bash
python run.py
```

The server will start at `http://localhost:5000`

## Testing the API

### Using cURL

#### 1. Admin Login
```bash
curl -X POST http://localhost:5000/api/v1/admin/login \
  -H "Content-Type: application/json" \
  -d "{\"email\": \"admin@university.edu\", \"password\": \"admin123\"}"
```

#### 2. Get Dashboard
```bash
curl http://localhost:5000/api/v1/admin/dashboard
```

#### 3. Create Academic Session
```bash
curl -X POST http://localhost:5000/api/v1/academic-sessions \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Spring 2026\",
    \"academic_year\": \"2025-2026\",
    \"start_date\": \"2026-02-01\",
    \"end_date\": \"2026-06-30\",
    \"is_active\": false,
    \"admin_id\": 1
  }"
```

#### 4. Create Major
```bash
curl -X POST http://localhost:5000/api/v1/majors \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Software Engineering\",
    \"description\": \"4-year software engineering program\",
    \"academic_year\": \"2025-2026\",
    \"semester\": 1,
    \"admin_id\": 1
  }"
```

#### 5. Create Classroom
```bash
curl -X POST http://localhost:5000/api/v1/classrooms \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Lab 103\",
    \"capacity\": 30,
    \"building\": \"Engineering Wing\",
    \"equipment\": \"Computers, Projector, Whiteboard\",
    \"admin_id\": 1
  }"
```

#### 6. Create Module
```bash
curl -X POST http://localhost:5000/api/v1/modules \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Web Development\",
    \"code\": \"CS301\",
    \"description\": \"Modern web development techniques\",
    \"credits\": 6,
    \"major_id\": 1,
    \"admin_id\": 1
  }"
```

#### 7. Create Element
```bash
curl -X POST http://localhost:5000/api/v1/elements \
  -H "Content-Type: application/json" \
  -d "{
    \"name\": \"Web Development Theory\",
    \"code\": \"CS301-COURS\",
    \"description\": \"Theoretical concepts of web development\"
  }"
```

#### 8. Link Module to Element
```bash
curl -X POST http://localhost:5000/api/v1/module-elements \
  -H "Content-Type: application/json" \
  -d "{
    \"module_id\": 1,
    \"element_id\": 1,
    \"cours_hours\": 30,
    \"td_hours\": 20,
    \"tp_hours\": 20,
    \"priority_level\": 4,
    \"preferred_time_slot\": \"morning\"
  }"
```

### Using Postman or Thunder Client

1. Import the API endpoints from [ADMIN_API_DOCUMENTATION.md](ADMIN_API_DOCUMENTATION.md)
2. Create a new environment with base URL: `http://localhost:5000/api/v1`
3. Test each endpoint according to the documentation

## Verification Checklist

After setup, verify the following:

- [ ] Server starts without errors
- [ ] Can login as admin
- [ ] Dashboard displays statistics
- [ ] Can create academic session
- [ ] Can create major
- [ ] Can create classroom
- [ ] Can create module
- [ ] Can create element
- [ ] Can link module to element
- [ ] All CRUD operations work
- [ ] Notifications are created for new academic sessions

## Common Issues

### Issue: Migration fails
**Solution**: Make sure database exists and credentials are correct in `.env`

### Issue: Import errors
**Solution**: Install all dependencies: `pip install -r requirements.txt`

### Issue: "Table already exists" error
**Solution**: Drop the database and recreate it, then run migrations again

### Issue: Password verification fails
**Solution**: Make sure you're using the hashed password from seed script

### Issue: Foreign key constraint fails
**Solution**: Ensure you create admin user first, then use correct admin_id

## File Locations

- **API Documentation**: `ADMIN_API_DOCUMENTATION.md`
- **Implementation Summary**: `docs/legacy/PHASE1_IMPLEMENTATION_SUMMARY.md`
- **Migration Instructions**: `migration_instructions.py`
- **Sample Data Seeder**: `seed_admin_data.py`
- **Test Script**: `test_phase1.py`

## Next Steps

After successful setup:

1. Review the [API Documentation](ADMIN_API_DOCUMENTATION.md)
2. Test all endpoints
3. Implement frontend integration
4. Add authentication middleware (JWT)
5. Proceed to Phase 2 implementation

## Support

For detailed API usage, see [ADMIN_API_DOCUMENTATION.md](ADMIN_API_DOCUMENTATION.md)

For implementation details, see [PHASE1_IMPLEMENTATION_SUMMARY.md](../../../docs/legacy/PHASE1_IMPLEMENTATION_SUMMARY.md)

---

**Happy Coding!** 🚀
