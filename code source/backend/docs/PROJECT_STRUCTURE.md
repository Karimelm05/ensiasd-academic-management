# Backend Project Structure

> **Note:** the `PHASE*` documents listed below now live in [`docs/legacy/`](../../../docs/legacy/).

This document describes the organized structure of the backend application.

## Directory Organization

```
backend/
├── app/                          # Main application package
│   ├── controllers/              # Business logic layer
│   │   ├── admin/                # Admin-specific controllers
│   │   │   ├── academic_session_controller.py
│   │   │   ├── admin_controller.py
│   │   │   ├── classroom_controller.py
│   │   │   ├── element_controller.py
│   │   │   ├── major_controller.py
│   │   │   ├── module_controller.py
│   │   │   ├── module_element_controller.py
│   │   │   ├── professor_availability_controller.py
│   │   │   ├── professor_controller.py
│   │   │   ├── professor_type_controller.py
│   │   │   ├── student_controller.py
│   │   │   └── teaching_assignment_controller.py
│   │   └── user_controller.py
│   ├── routes/                   # Route blueprints
│   │   ├── admin/                # Admin route blueprints
│   │   │   ├── academic_session_routes.py
│   │   │   ├── admin_routes.py
│   │   │   ├── classroom_routes.py
│   │   │   ├── element_routes.py
│   │   │   ├── major_routes.py
│   │   │   ├── module_element_routes.py
│   │   │   ├── module_routes.py
│   │   │   ├── professor_availability_routes.py
│   │   │   ├── professor_routes.py
│   │   │   ├── professor_type_routes.py
│   │   │   ├── student_routes.py
│   │   │   └── teaching_assignment_routes.py
│   │   ├── api.py                # Main API blueprint aggregator
│   │   ├── main.py               # General routes (health check, etc.)
│   │   └── user_routes.py        # User-specific routes
│   ├── models.py                 # Database models
│   └── __init__.py               # Flask app factory
├── docs/                         # Documentation
│   ├── ADMIN_API_DOCUMENTATION.md
│   ├── API_QUICK_REFERENCE.md
│   ├── PHASE1_IMPLEMENTATION_SUMMARY.md
│   ├── PHASE2_IMPLEMENTATION_GUIDE.md
│   ├── PHASE2_OVERVIEW.md
│   ├── PHASE2_SUMMARY.md
│   ├── PHASE3_API_REFERENCE.md
│   ├── PHASE3_IMPLEMENTATION_SUMMARY.md
│   ├── PHASE3_OVERVIEW.md
│   ├── PHASE3_QUICK_START.md
│   ├── PHASE4_API_REFERENCE.md
│   ├── PHASE4_COMPLETE.md
│   ├── PHASE4_IMPLEMENTATION_SUMMARY.md
│   ├── PHASE4_OVERVIEW.md
│   ├── PHASE4_QUICK_START.md
│   ├── PHASE4_WORKFLOW_DIAGRAM.md
│   ├── QUICK_START_GUIDE.md
│   ├── README.md
│   └── WORKFLOW_DIAGRAM.md
├── migrations/                   # Alembic database migrations
│   └── versions/
├── scripts/                      # Utility scripts
│   ├── seed/                     # Database seeding scripts
│   │   ├── seed_academic_session.py
│   │   ├── seed_admin_data.py
│   │   └── seed_professor_types.py
│   └── tests/                    # Test scripts
│       ├── test_phase1.py
│       ├── test_phase2.py
│       ├── test_phase3.py
│       └── test_phase4.py
├── config.py                     # Application configuration
├── migration_instructions.py     # Migration helper script
├── requirements.txt              # Python dependencies
└── run.py                        # Application entry point
```

## Route Organization

The API routes have been refactored from a monolithic `api.py` file into modular blueprints:

### Main API Blueprint (`app/routes/api.py`)
- Aggregates all sub-blueprints
- Registered at `/api/v1`

### User Routes (`app/routes/user_routes.py`)
- General user endpoints
- Prefix: `/users`

### Admin Routes (`app/routes/admin/`)

Each admin route module is focused on a specific domain:

| Module | Prefix | Purpose |
|--------|--------|---------|
| `admin_routes.py` | `/admin` | Admin authentication & dashboard |
| `academic_session_routes.py` | `/academic-sessions` | Academic year/semester management |
| `major_routes.py` | `/majors` | Academic programs/specializations |
| `classroom_routes.py` | `/classrooms` | Physical classroom resources |
| `module_routes.py` | `/modules` | Course modules |
| `element_routes.py` | `/elements` | Module sub-components |
| `module_element_routes.py` | `/module-elements` | Module-element associations |
| `professor_type_routes.py` | `/professor-types` | Professor categories |
| `professor_routes.py` | `/professors` | Professor management |
| `professor_availability_routes.py` | `/availabilities` | Professor schedules |
| `student_routes.py` | `/students` | Student management |
| `teaching_assignment_routes.py` | `/teaching-assignments` | Professor-to-module assignments |

## Benefits of New Structure

### 1. **Modularity**
- Each route file handles a single domain
- Easy to locate and modify specific functionality
- Reduced merge conflicts in team environments

### 2. **Maintainability**
- Small, focused files (~50-100 lines each)
- Clear separation of concerns
- Easier to test individual modules

### 3. **Scalability**
- Simple to add new route modules
- Blueprint architecture allows for easy versioning
- Can register/unregister features easily

### 4. **Organization**
- Documentation centralized in `docs/`
- Scripts separated by purpose (seed vs tests)
- Clean root directory

## Running the Application

1. **Activate virtual environment:**
   ```bash
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/Mac
   ```

2. **Run database migrations:**
   ```bash
   flask db upgrade
   ```

3. **Seed initial data (optional):**
   ```bash
   python scripts/seed/seed_academic_session.py
   python scripts/seed/seed_admin_data.py
   python scripts/seed/seed_professor_types.py
   ```

4. **Start the application:**
   ```bash
   python run.py
   ```

5. **Run tests:**
   ```bash
   python scripts/tests/test_phase1.py
   python scripts/tests/test_phase2.py
   python scripts/tests/test_phase3.py
   python scripts/tests/test_phase4.py
   ```

## API Documentation

- **Quick Start:** See `docs/QUICK_START_GUIDE.md`
- **API Reference:** See `docs/API_QUICK_REFERENCE.md`
- **Admin API:** See `docs/ADMIN_API_DOCUMENTATION.md`
- **Phase Documentation:** See `docs/PHASE*_*.md` files

## Contributing

When adding new features:

1. Create controller in `app/controllers/` or `app/controllers/admin/`
2. Create route blueprint in `app/routes/` or `app/routes/admin/`
3. Register blueprint in `app/routes/api.py`
4. Add tests in `scripts/tests/`
5. Update relevant documentation in `docs/`

## Migration Notes

If you're updating from the old structure:
- All route URLs remain the same (backward compatible)
- Import paths have changed - update any external scripts
- Seed and test scripts moved to `scripts/` folder
