# Academic Management System - Backend

Flask-based REST API for managing academic resources, scheduling, and timetable generation using Google OR-Tools and Pandas analytics.

---

## 🚀 Setup & Installation (Linux First)

### 1. Prerequisites

#### Linux (Arch Linux)
```bash
sudo pacman -S uv mariadb nodejs pnpm
# Initialize and start MariaDB service
sudo mariadb-install-db --user=mysql --basedir=/usr --datadir=/var/lib/mysql
sudo systemctl enable --now mariadb
```

#### Linux (Ubuntu / Debian)
Ubuntu 24.04 ships Python 3.12. On other releases, install Python 3.12 first, or use `uv`.

```bash
sudo apt update
sudo apt install python3 python3-venv mariadb-server nodejs npm
sudo systemctl enable --now mariadb
```

> **Python 3.12 is required:** the pinned `ortools==9.8.3296` does not install on Python 3.14 (the default on Arch).

> **Windows Note:** Install Python 3.12, MySQL / MariaDB Server (or XAMPP/WAMP), Node.js, and pnpm. Ensure MySQL service is running on port 3306.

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

All commands below run from the backend folder (`cd "code source/backend"`).

Create and activate a Python 3.12 virtual environment, then install dependencies:

```bash
# Create virtual environment (without uv: python3.12 -m venv .venv)
uv venv --seed --python 3.12 .venv

# Activate virtual environment
source .venv/bin/activate
```

> **Windows Note (PowerShell):**
> ```powershell
> py -3.12 -m venv .venv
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

Generate your own secret key and paste it into `SECRET_KEY` in `.env`. The app refuses to start with an empty key or a placeholder published in this repository:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Then set `DEV_DATABASE_URL` to your database (see the table below).

#### Environment Variables Explained

| Variable | Required | Description | Example |
|---|---|---|---|
| `SECRET_KEY` | **Yes** | Key that signs the login tokens. No default. | output of the command above |
| `DEV_DATABASE_URL` | **Yes** | Connection string for the development database. | `mysql+mysqlconnector://scheduler:scheduler_password@localhost:3306/scheduler_dev` |
| `DATABASE_URL` | No | Production database connection string. | `mysql+mysqlconnector://user:pass@host/prod_db` |
| `FLASK_CONFIG` | No | `development` or `production`. | `development` |
| `CORS_ORIGINS` | No | Comma-separated frontend origins (default: `http://localhost:3000,http://127.0.0.1:3000`). | `http://localhost:3000` |
| `AUTH_ENABLED` | No | Token and role checks (`true` by default). `false` switches them all off: local demos only. | `true` |
| `MAIL_SERVER` | No | SMTP server hostname for emails. | `smtp.gmail.com` |
| `MAIL_PORT` | No | SMTP server port (587 for TLS, 465 for SSL). | `587` |
| `MAIL_USE_TLS` | No | Enable TLS encryption (`True` / `False`). | `True` |
| `MAIL_USE_SSL` | No | Enable SSL encryption (`True` / `False`). | `False` |
| `MAIL_USERNAME` | No | SMTP username / sender address. | `notifications@ensiasd.ac.ma` |
| `MAIL_PASSWORD` | No | SMTP application password. | `your-smtp-app-password` |
| `MAIL_DEFAULT_SENDER`| No | Default From address for notifications. | `notifications@ensiasd.ac.ma` |

---

### 4. Database Setup & Initialization

Build the schema, then tell Alembic that the database is up to date:

```bash
flask --app run init-db         # creates the database if needed, then the tables
flask --app run db stamp head
```

Do **not** run `flask --app run db upgrade` on a new database: the migration chain inherited from G1 fails on an empty database (see [`docs/MIGRATIONS.md`](../../docs/MIGRATIONS.md)).

`python run.py` creates the tables only when the database does not exist yet. If you created the database in step 2, `init-db` is required.

---

### 5. Seed Initial Data

Populate the database with example majors, modules, classrooms, users and schedules:

```bash
python -m scripts.seed.seed_all
```

Example accounts (weak public passwords, for local use only):

| Role | Email | Password |
|---|---|---|
| Admin | `admin@university.edu` | `admin123` |
| Professor | `john.smith@university.edu` | `prof123` |
| Student | `alice.johnson@student.edu` | `student123` |

---

### 6. Start the Server

```bash
python run.py
```
The API server will start on **`http://localhost:5000`** (Base API URL: `http://localhost:5000/api/v1`).

---

## 🔐 Authentication & Login Flow

The API uses a signed token (`itsdangerous`) and checks the user's role on every request.

1. **Log in:** Send a `POST` request to `/api/v1/auth/login`:
   ```bash
   curl -X POST http://localhost:5000/api/v1/auth/login \
     -H "Content-Type: application/json" \
     -d '{"email": "admin@university.edu", "password": "admin123"}'
   ```
   **Response (200 OK, shortened):**
   ```json
   {
     "message": "Login successful",
     "token": "<token>",
     "role": "admin",
     "user": { "id": 1, "name": "...", "email": "admin@university.edu", "type": "admin" }
   }
   ```

2. **Authenticate Requests:** Send the token in the `Authorization` header (replace `<token>`):
   ```bash
   curl -H "Authorization: Bearer <token>" http://localhost:5000/api/v1/analytics/overview
   ```

Without a valid token the API answers `401`. Analytics and `/admin/*` are admin only, and so is every write request (`403` for other roles).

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
├── tests/                # Automated pytest suite (in-memory SQLite)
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
- `POST /timetable-generation/requests` - Create a timetable generation request.
- `GET /timetable-generation/requests` - List generation requests and execution status.
- `GET /timetable-generation/{id}/conflicts` - View unresolved scheduling conflicts.
- `POST /timetable-generation/conflicts/{id}/resolve` - Resolve conflicts via automated strategies (`change_room`, `shift_time`, `change_day`, `delete_schedule`) or manual notes.
- `POST /timetable-generation/{id}/publish` - Publish generated timetable.

### Resource Management
- Users & Auth: `/auth/login`, `/auth/logout`, `/users`
- Academic Structure: `/academic-sessions`, `/majors`, `/modules`, `/elements`, `/module-elements`
- Faculty & Rooms: `/professors`, `/professor-types`, `/availabilities`, `/classrooms`
- Students & Enrollment: `/students`, `/teaching-assignments`
- Events: `/events`, `/event-schedules` (known limitation: the `GET` routes of `/event-schedules` answer `500`)

---

## 🛠️ Troubleshooting

- **Database Connection Error (`Can't connect to MySQL server on 'localhost:3306'`):**
  Ensure MariaDB or MySQL is actively running:
  ```bash
  sudo systemctl status mariadb   # or sudo systemctl start mariadb
  ```
  On Windows, ensure MySQL Service is running in the Windows Services manager or XAMPP Control Panel.
- **`RuntimeError: SECRET_KEY is not set or is a public placeholder`:**
  Copy `.env.example` to `.env` and set `SECRET_KEY` to your own generated value.
- **Port 5000 in Use:**
  If another process uses port 5000, specify a different port when running:
  ```bash
  flask --app run run --port 5001
  ```
