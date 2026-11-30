# Academic Scheduling Backend

> **Note:** This document is historical. For the current Linux-first setup, see
> [`../README.md`](../README.md). Archived G1 phase documents live in
> [`docs/legacy/`](../../../docs/legacy/).

This is a Flask-based backend application for an academic scheduling system. It follows an MVC-like pattern and uses Flask-SQLAlchemy for database interaction with MySQL.


## Setup and Installation

### Prerequisites

- Python 3.8+
- MySQL Server
- A virtual environment tool (`venv`)

### 1. Clone the Repository

```bash
# This step is already done as you are in the project
```

### 2. Set up the Backend Environment

Navigate to the `backend` directory:

```bash
cd backend
```

Create and activate a Python virtual environment:

```bash
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the `backend` directory by copying the example file:

```bash
copy .env.example .env  # On Windows
# cp .env.example .env  # On macOS/Linux
```

Open the `.env` file and update the `DEV_DATABASE_URL` with your MySQL connection details. **Remember to replace `your_mysql_password` with your actual MySQL root password.**

```
# .env
SECRET_KEY='a-super-secret-key-that-is-long-and-random'
FLASK_CONFIG='development'
DEV_DATABASE_URL='mysql+mysqlconnector://root:your_mysql_password@localhost/scheduler_dev'
```

### 5. Create the Database

Make sure your MySQL server is running. You need to create the database `scheduler_dev` manually before running the application for the first time.

You can do this via the MySQL command line or a GUI tool:

```sql
CREATE DATABASE scheduler_dev;
```

## Running the Application

Once the setup is complete, you can run the application. The application will automatically check for the database and create the tables if they don't exist.

```bash
python run.py
```

The application will start on `http://127.0.0.1:5000`.

- **API Health Check:** [http://127.0.0.1:5000/health](http://127.0.0.1:5000/health)
- **Example API Endpoint:** [http://127.0.0.1:5000/api/v1/users](http://127.0.0.1:5000/api/v1/users)

## Database Migrations

This project uses `Flask-Migrate` to handle database schema changes.

1.  **Initialize Migrations** (only needs to be done once):

    ```bash
    flask db init
    ```

2.  **Create a New Migration:**

    Whenever you change the models in `app/models.py`, you need to generate a new migration script:

    ```bash
    flask db migrate -m "Short description of changes"
    ```

3.  **Apply the Migration:**

    To apply the changes to your database schema:

    ```bash
    flask db upgrade
    ```

    ## Quick CLI Commands (set `FLASK_APP` and run migrations)

    When using the `flask` CLI you must tell Flask where your application factory lives. In this project the entry point is `run.py` in the `backend` folder.

    PowerShell (Windows):

    ```powershell
    # from backend directory
    $env:FLASK_APP = "run.py"
    $env:FLASK_ENV = "development"    # optional

    # Create database if missing and create tables via the custom command
    flask init-db

    # Use Flask-Migrate to manage schema changes
    flask db init        # only once (skip if migrations/ already exists)
    flask db migrate -m "describe changes"
    flask db upgrade

    # Or start the app directly
    python run.py
    ```

    Notes:
    - If you see "No such command 'init-db'" make sure `FLASK_APP` is set to `run.py` and you are running the command from the `backend` directory.
    - `flask init-db` is a custom CLI command defined in `run.py` that will create the database (if missing) and call `db.create_all()` to create tables from your models.

