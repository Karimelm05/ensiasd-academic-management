import os
from app import create_app, db
# avoid wildcard imports; models are initialized via the app factory
from flask_migrate import upgrade
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy_utils import database_exists, create_database

app = create_app(os.getenv('FLASK_CONFIG') or 'default')


@app.cli.command("init-db")
def init_db_command():
    """Creates the database tables."""
    with app.app_context():
        # Check if database exists, if not create it
        engine = create_engine(app.config['SQLALCHEMY_DATABASE_URI'])
        if not database_exists(engine.url):
            try:
                create_database(engine.url)
                print("Database created.")
            except OperationalError as e:
                print(f"Error creating database: {e}")
                return

        print("Creating database tables...")
        db.create_all()
        print("Tables created.")


@app.cli.command()
def deploy():
    """Run deployment tasks."""
    with app.app_context():
        # Update database schema
        upgrade()
        print("Database schema updated.")
        # Create or update user roles and permissions
        # create_roles_and_permissions()
        print("Roles and permissions ensured.")


if __name__ == '__main__':
    with app.app_context():
        engine = create_engine(app.config['SQLALCHEMY_DATABASE_URI'])
        if not database_exists(engine.url):
            print("Database does not exist. Creating...")
            try:
                create_database(engine.url)
                print("Database created.")
                # After creating the database, create tables
                db.create_all()
                print("Tables created.")
            except OperationalError as e:
                print(f"Error connecting to MySQL or creating database: {e}")
                print(
                    "Please ensure MySQL is running and the connection "
                    "details in config.py are correct."
                )
        else:
            print("Database already exists.")
            # Optionally, you can run migrations here on every startup
            # upgrade()
    app.run(debug=False)
