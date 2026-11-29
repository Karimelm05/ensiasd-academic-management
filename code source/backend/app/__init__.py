from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from config import config
from .utils.logger import setup_logger
from .utils.email_service import init_mail

db = SQLAlchemy()
migrate = Migrate()


def create_app(config_name='default'):
    """
    Application factory function.
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Require SECRET_KEY for non-testing environments
    if not app.config.get('TESTING') and not app.config.get('SECRET_KEY'):
        raise RuntimeError(
            "SECRET_KEY is not set: copy .env.example to .env"
        )

    # Setup logging
    setup_logger(app)

    # Initialize email service
    init_mail(app)

    db.init_app(app)
    migrate.init_app(app, db)

    # Enable CORS for frontend access
    CORS(app,
         origins=app.config['CORS_ORIGINS'],
         methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization"],
         supports_credentials=True)

    # Register blueprints here
    from .routes.main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    from .routes.api import api as api_blueprint
    app.register_blueprint(api_blueprint, url_prefix='/api/v1')

    return app
