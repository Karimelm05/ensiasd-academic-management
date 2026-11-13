# Academic Management System - Backend

Flask-based REST API for managing academic resources, scheduling, and **AI-powered timetable generation**.

## 🚀 Quick Start

1. **Setup environment:**
   ```bash
   # Create Environment 
   python -m venv .venv
   # Activate virtual environment
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/Mac

   source .venv/Scripts/activate #bash
   
   # Install dependencies
   pip install -r requirements.txt
   ```

2. **Configure database:**
   - Copy `.env.example` to `.env`
   - Update database credentials in `.env`

3. **Configure Email service:**
   follow instructions from this website : https://medium.com/rails-to-rescue/how-to-set-up-smtp-credentials-with-gmail-for-your-app-send-email-cf236d11087d

   - when you create the project and get the password replace it in your .env
   ` 
      # Email Configuration

         #=========Dont't change this============
         MAIL_SERVER='smtp.gmail.com'
         MAIL_PORT=587
         MAIL_USE_TLS=True
         MAIL_USE_SSL=False
         #=======================================

         #==============Update it ===============
         MAIL_USERNAME='your-email@gmail.com'
         MAIL_PASSWORD='your-app-password'
         MAIL_DEFAULT_SENDER='your-email@gmail.com'
    `



4. **Seed data (optional):**
   - You can run individual seeders or the master seeder that runs all seeders in order.
   - From the `backend` folder, activate your virtualenv then run:
   ```powershell
   .venv\Scripts\Activate.ps1  # (Windows PowerShell)
   python -m scripts.seed.seed_all
   ```

6. **Start server:**
   ```bash
   python run.py
   ```



## 📚 Documentation

### Phase Documentation
- **[Phase 5 Overview](docs/PHASE5_OVERVIEW.md)** - AI-Powered Timetable Generation
- **[Phase 5 Quick Start](docs/PHASE5_QUICK_START.md)** - Get started with AI generation
- **[Phase 5 API Reference](docs/PHASE5_API_REFERENCE.md)** - Complete API docs
- **[Phase 5 Implementation](docs/PHASE5_IMPLEMENTATION_SUMMARY.md)** - Technical details
- **[Phase 6 Overview](docs/PHASE6_OVERVIEW.md)** - Event Management System
- **[Phase 6 Quick Start](docs/PHASE6_QUICK_START.md)** - Event management guide
- **[Phase 6 API Reference](docs/PHASE6_API_REFERENCE.md)** - Event API docs
- **[Phase 6 Implementation](docs/PHASE6_IMPLEMENTATION_SUMMARY.md)** - Implementation details

### General Documentation
- **[Project Structure](docs/PROJECT_STRUCTURE.md)** - Complete directory organization
- **[Reorganization Summary](docs/REORGANIZATION_SUMMARY.md)** - Recent refactoring details
- **[Quick Start Guide](docs/QUICK_START_GUIDE.md)** - Getting started guide
- **[API Reference](docs/API_QUICK_REFERENCE.md)** - API endpoint documentation
- **[Admin API](docs/ADMIN_API_DOCUMENTATION.md)** - Admin-specific endpoints

## 🏗️ Project Structure

```
backend/
├── app/                  # Main application
│   ├── controllers/      # Business logic
│   │   └── admin/        # Admin controllers
│   │       ├── scheduling_constraint_controller.py  # Phase 5
│   │       ├── timetable_generation_controller.py   # Phase 5
│   │       ├── event_controller.py                  # NEW: Phase 6
│   │       └── event_schedule_controller.py         # NEW: Phase 6
│   ├── routes/           # API blueprints
│   │   └── admin/        # Admin routes
│   │       ├── scheduling_constraint_routes.py     # Phase 5
│   │       ├── timetable_generation_routes.py      # Phase 5
│   │       ├── event_routes.py                     # NEW: Phase 6
│   │       └── event_schedule_routes.py            # NEW: Phase 6
│   ├── services/         # Business services
│   │   └── ai_timetable_generator.py  # OR-Tools engine
│   └── models.py         # Database models (enhanced for Phase 5 & 6)
├── docs/                 # Documentation
│   ├── PHASE5_OVERVIEW.md                 
│   ├── PHASE5_QUICK_START.md              
│   ├── PHASE5_API_REFERENCE.md            
│   ├── PHASE5_IMPLEMENTATION_SUMMARY.md   
│   ├── PHASE6_OVERVIEW.md                 # NEW
│   ├── PHASE6_QUICK_START.md              # NEW
│   ├── PHASE6_API_REFERENCE.md            # NEW
│   └── PHASE6_IMPLEMENTATION_SUMMARY.md   # NEW
├── migrations/           # Database migrations
│   └── versions/
│       ├── d4f6g908hj3d_phase_5_implementation.py  
│       └── e5g7h019ik4e_phase_6_implementation.py  # NEW
├── scripts/              # Utility scripts
│   ├── seed/             # Data seeding
│   │   ├── seed_events.py                # NEW: Phase 6
│   │   └── seed_event_schedules.py       # NEW: Phase 6
│   └── tests/            # Test scripts
├── config.py             # Configuration
├── requirements.txt      # Dependencies (includes ortools)
└── run.py                # Entry point
```

## ✨ Features

### Phase 6: Event Management System 📅 (NEW)
- **Multiple Event Types** - Exams, TP Sessions, Conferences, Workshops, Ceremonies
- **Smart Scheduling** - Capacity validation and conflict detection
- **Module Linkage** - Connect exams/TPs to course elements
- **Participant Management** - Target students, professors, or all
- **Automated Notifications** - Alert participants of new events
- **Conflict Detection** - Check classroom and professor availability

### Phase 5: AI-Powered Timetable Generation 🤖
- **Automatic Schedule Generation** using Google OR-Tools
- **Constraint Management** - Define scheduling rules and requirements
- **Conflict Detection** - Automatic identification of scheduling conflicts
- **Manual Override** - Admin can adjust AI-generated schedules
- **Multiple Generation Modes** - Full, Partial, Optimization
- **Real-time Progress Tracking** - Monitor generation steps
- **Publish System** - Distribute schedules to users

### Core Features
- User management (Admin, Professor, Student)
- Academic session management
- Major and module organization
- Classroom and resource tracking
- Professor availability management
- Teaching assignment system
- Enrollment tracking

## 🔌 API Overview

Base URL: `http://localhost:5000/api/v1`

### Main Endpoints

#### Phase 6: Event Management
- **Events:** `/events`
- **Event Types:** `/events/type/{type}`
- **Event Schedules:** `/event-schedules`
- **Conflict Check:** `/event-schedules/check-conflicts`
- **Upcoming Events:** `/events/upcoming`

#### Phase 5: AI Timetable Generation
- **Constraints:** `/scheduling-constraints`
- **Generation:** `/timetable-generation/requests`
- **Schedules:** `/timetable-generation/{generation_id}/schedules`
- **Conflicts:** `/timetable-generation/{generation_id}/conflicts`
- **Publish:** `/timetable-generation/{generation_id}/publish`

#### Core Endpoints
- **Users:** `/users`
- **Admin:** `/admin`
- **Academic Sessions:** `/academic-sessions`
- **Majors:** `/majors`
- **Classrooms:** `/classrooms`
- **Modules:** `/modules`
- **Elements:** `/elements`
- **Module Elements:** `/module-elements`
- **Professor Types:** `/professor-types`
- **Professors:** `/professors`
- **Availabilities:** `/availabilities`
- **Students:** `/students`
- **Teaching Assignments:** `/teaching-assignments`

## 🧪 Testing

Run phase tests:
```bash
# Activate virtualenv (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Run all tests (example - runs the test runner script)
python scripts/test_api.py

# Or run the phase-by-phase test scripts individually:
python scripts/tests/test_phase1.py
python scripts/tests/test_phase2.py
python scripts/tests/test_phase3.py
python scripts/tests/test_phase4.py
```

## 🎯 Quick Example: Generate Timetable

```bash
# 1. Create default constraints (one-time setup)
curl -X POST http://localhost:5000/api/v1/scheduling-constraints/global/default

# Services contain complex business logic (e.g., AI generation)
- Models define database schema in `app/models.py`
- All blueprints are registered in `app/routes/api.py`

### Tech Stack
- **Framework:** Flask
- **Database:** MySQL
- **ORM:** SQLAlchemy
- **Migrations:** Alembic
- **AI Solver:** Google OR-Tools (Phase 5)

## 📦 Dependencies

Key packages:
- `Flask` - Web framework
- `Flask-SQLAlchemy` - Database ORM
- `Flask-Migrate` - Database migrations
- `ortools` - Google's constraint solver (Phase 5)
- `mysql-connector-python` - MySQL driver

## 🤝 Contributing

1. Create feature in appropriate controller
2. Add routes in corresponding blueprint
3. Register blueprint if new
4. Add tests
5. Update documentation

## 📄 License

[Your License Here]

---

## 🎓 Phase Progress

✅ **Phase 1:** Basic Models & User Management  
✅ **Phase 2:** Academic Structure (Majors, Modules)  
✅ **Phase 3:** Professor & Teaching Assignments  
✅ **Phase 4:** Enrollments & Events  
✅ **Phase 5:** AI-Powered Timetable Generation 🤖  
✅ **Phase 6:** Event Management System 📅  

**Current Status:** Phase 6 Complete - Production Ready!st:5000/api/v1/timetable-generation/requests/1

# 4. View schedules
curl http://localhost:5000/api/v1/timetable-generation/abc-123/schedules

# 5. Publish
curl -X POST http://localhost:5000/api/v1/timetable-generation/abc-123/publish
```

See **[Phase 5 Quick Start](docs/PHASE5_QUICK_START.md)** for detailed walkthrough.

## 🛠️ Development

The codebase follows a modular blueprint architecture:

- Each domain has its own route blueprint in `app/routes/admin/`
- Controllers handle business logic in `app/controllers/admin/`
- Models define database schema in `app/models.py`
- All blueprints are registered in `app/routes/api.py`

## Contributing

1. Create feature in appropriate controller
2. Add routes in corresponding blueprint
3. Register blueprint if new
4. Add tests
5. Update documentation

## License

[Your License Here]
