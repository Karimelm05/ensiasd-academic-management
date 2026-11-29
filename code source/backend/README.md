# Academic Management System - Backend

Flask-based REST API for managing academic resources, scheduling, and timetable generation using Google OR-Tools and Pandas analytics.

---

## 🚀 Setup & Installation (Linux First)

### 1. Prerequisites

#### Linux (Arch Linux)
```bash
sudo pacman -S python mariadb nodejs pnpm
# Initialize and start MariaDB service
sudo mariadb-install-db --user=mysql --basedir=/usr --datadir=/var/lib/mysql
sudo systemctl enable --now mariadb
```

#### Linux (Ubuntu / Debian)
```bash
sudo apt update
sudo apt install python3 python3-venv mariadb-server nodejs npm
sudo systemctl enable --now mariadb
```

> **Windows Note:** Install Python 3.10+, MySQL / MariaDB Server (or XAMPP/WAMP), Node.js, and pnpm. Ensure MySQL service is running on port 3306.

---

### 2. Create Database & User

Log into MariaDB/MySQL as root and create the database and user:

```bash
sudo mariadb -e "CREATE DATABASE scheduler_dev CHARACTER SET utf8mb4; CREATE USER 'scheduler'@'localhost' IDENTIFIED BY 'scheduler_password'; GRANT ALL ON scheduler_dev.* TO 'scheduler'@'localhost'; FLUSH PRIVILEGES;"
```

*(If using MySQL instead of MariaDB, substitute `sudo mysql` for `sudo mariadb`.)*

> **Windows Note:** In MySQL Command Line Client or MySQL Workbench:
> ```sql
> CREATE DATABASE scheduler_dev CHARACTER SET utf8mb4;
> CREATE USER 'scheduler'@'localhost' IDENTIFIED BY 'scheduler_password';
> GRANT ALL ON scheduler_dev.* TO 'scheduler'@'localhost';
> FLUSH PRIVILEGES;
> ```

---

### 3. Virtual Environment & Environment Configuration

Create and activate a virtual environment, then install dependencies:

```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate
```

> **Windows Note (PowerShell):**
> ```powershell
> python -m venv .venv
> .venv\Scripts\Activate.ps1
> ```

Install requirements:
```bash
pip install -r requirements.txt
```

Copy the example environment file and configure variables:
```bash
cp .env.example .env
```
*(On Windows: `copy .env.example .env`)*

#### Environment Variables Explained

| Variable | Required | Description | Example |
|---|---|---|---|
| `SECRET_KEY` | **Yes** | Cryptographic key used for session signing and JWT authentication tokens. | `super-secret-random-key-change-me` |
| `DEV_DATABASE_URL` | **Yes** | Connection string for development database. | `mysql+mysqlconnector://scheduler:scheduler_password@localhost:3306/scheduler_dev` |
| `DATABASE_URL` | No | Production database connection string. | `mysql+mysqlconnector://user:pass@host/prod_db` |
| `TEST_DATABASE_URL` | No | Database URL for automated tests (defaults to SQLite in-memory: `sqlite:///:memory:`). | `sqlite:///:memory:` |
| `CORS_ORIGINS` | No | Allowed frontend origins for CORS. | `http://localhost:3000` |
| `AUTH_ENABLED` | No | Flag to enforce JWT authentication (`true` / `false`, defaults to `true`). | `true` |
| `MAIL_SERVER` | No | SMTP server hostname for emails. | `smtp.gmail.com` |
| `MAIL_PORT` | No | SMTP server port (587 for TLS, 465 for SSL). | `587` |
| `MAIL_USE_TLS` | No | Enable TLS encryption (`True` / `False`). | `True` |
| `MAIL_USERNAME` | No | SMTP username / sender address. | `notifications@ensiasd.ac.ma` |
| `MAIL_PASSWORD` | No | SMTP application password. | `your-smtp-app-password` |
| `MAIL_DEFAULT_SENDER`| No | Default From address for notifications. | `notifications@ensiasd.ac.ma` |

---

### 4. Database Setup & Initialization

Build the database schema:

```bash
# Initialize tables using Flask CLI
flask init-db
```
*(Alternatively, running `python run.py` will auto-create missing tables on first startup).*

If managing schema migrations with Alembic:
```bash
flask db upgrade
```

---

### 5. Seed Initial Data

Populate the database with default departments, majors, modules, classrooms, and users:

```bash
python -m scripts.seed.seed_all
```

---

### 6. Start the Server

```bash
python run.py
```
The API server will start on **`http://localhost:5000`** (Base API URL: `http://localhost:5000/api/v1`).

---

## 🔐 Authentication & Login Flow

The system uses JWT token-based authentication:

1. **Log in:** Send a `POST` request to `/api/v1/auth/login`:
   ```bash
   curl -X POST http://localhost:5000/api/v1/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email": "admin@ensiasd.ac.ma", "password": "adminpassword"}'
   ```
   **Response (200 OK):**
   ```json
   {
     "message": "Login successful",
     "token": "<jwt-token-string>",
     "user": {
       "id": 1,
       "name": "Administrator",
       "email": "admin@ensiasd.ac.ma",
       "type": "admin"
     }
   }
   ```

2. **Authenticate Requests:** Include the token in the `Authorization` header for protected endpoints:
   ```bash
   curl -H "Authorization: Bearer <jwt-token-string>" http://localhost:5000/api/v1/analytics/overview
   ```

---

## 🧪 Running Automated Tests

Tests run against an isolated **in-memory SQLite database** without requiring a live MySQL instance.

Install test dependencies and run `pytest`:

```bash
# Install development and test packages (pytest, fixtures)
pip install -r requirements-dev.txt

# Run test suite
pytest -q

# Run with verbose output
pytest -v
```

> If `requirements-dev.txt` is not present in an older checkout, `pip install pytest`
> is enough: the tests only need pytest and the project requirements.

To run a specific test suite:
```bash
pytest tests/test_analytics.py -v
```

---

## 🏗️ Project Structure

```
backend/
├── app/                  # Application source
│   ├── controllers/      # Business logic controllers
│   │   └── admin/        # Admin domain controllers
│   ├── routes/           # REST API blueprint routes
│   │   ├── admin/        # Admin routes (analytics, conflicts, sessions)
│   │   ├── auth_routes.py
│   │   └── api.py        # Central blueprint registry
│   ├── services/         # Core domain services
│   │   ├── advanced_timetable_generator.py  # Google OR-Tools CP-SAT engine
│   │   └── analytics_service.py             # Pandas analytics & metrics calculation
│   ├── utils/            # Shared utilities & validators
│   │   └── validators.py # Request data validation
│   ├── models.py         # SQLAlchemy database models
│   └── __init__.py       # Application factory
├── scripts/              # Helper & administrative scripts
│   ├── seed/             # Database seeders
│   └── make_heatmap.py   # Generates room occupancy heatmap image
├── tests/                # Automated pytest test suite
│   ├── conftest.py       # Fixtures & in-memory test DB config
│   └── test_analytics.py # Analytics pure functions & API tests
├── config.py             # Environment configurations
├── requirements.txt      # Production dependencies
└── run.py                # Server entry point
```

---

## 🔌 API Quick Reference

Base URL: `http://localhost:5000/api/v1`

### Analytics & Quality Metrics
- `GET /analytics/overview` - Scheduled hours per professor, session counts, room occupancy matrix, timetable efficiency score.

### Timetable Generation & Constraints
- `POST /scheduling-constraints/global/default` - Initialize default constraints.
- `POST /timetable-generation/generate` - Trigger asynchronous schedule generation.
- `GET /timetable-generation/requests` - List generation requests and execution status.
- `GET /timetable-generation/{id}/conflicts` - View unresolved scheduling conflicts.
- `POST /timetable-generation/conflicts/{id}/resolve` - Resolve conflicts via automated strategies (`change_room`, `shift_time`, `change_day`, `delete_schedule`) or manual notes.
- `POST /timetable-generation/{id}/publish` - Publish generated timetable.

### Resource Management
- Users & Auth: `/auth/login`, `/auth/logout`, `/users`
- Academic Structure: `/academic-sessions`, `/majors`, `/modules`, `/elements`, `/module-elements`
- Faculty & Rooms: `/professors`, `/professor-types`, `/availabilities`, `/classrooms`
- Students & Enrollment: `/students`, `/teaching-assignments`
- Events: `/events`, `/event-schedules`

---

## 🛠️ Troubleshooting

- **Database Connection Error (`Can't connect to MySQL server on 'localhost:3306'`):**
  Ensure MariaDB or MySQL is actively running:
  ```bash
  sudo systemctl status mariadb   # or sudo systemctl start mariadb
  ```
  On Windows, ensure MySQL Service is running in the Windows Services manager or XAMPP Control Panel.
- **Missing `SECRET_KEY` Warning/Error:**
  Make sure you copied `.env.example` to `.env` and defined a non-empty `SECRET_KEY`.
- **Port 5000 in Use:**
  If another process uses port 5000, specify a different port when running:
  ```bash
  flask run --port 5001
  ```
