from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from config import config
from .utils.logger import setup_logger
from .utils.email_service import init_mail

db = SQLAlchemy()
migrate = Migrate()


# Keys printed in this repository: anyone could sign an admin token with them.
PUBLIC_SECRET_KEYS = {
    'your-secret-key',
    'your-secret-key-here',
    'a-hard-to-guess-string',
    'a-super-secret-key-that-is-long-and-random',
}


def create_app(config_name='default'):
    """
    Application factory function.
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Require SECRET_KEY for non-testing environments
    secret_key = app.config.get('SECRET_KEY')
    if not app.config.get('TESTING') and (not secret_key or secret_key in PUBLIC_SECRET_KEYS):
        raise RuntimeError(
            "SECRET_KEY is not set or is a public placeholder: copy .env.example to .env "
            "and set your own value "
            "(python -c \"import secrets; print(secrets.token_hex(32))\")"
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

    from .utils.validators import register_error_handlers; register_error_handlers(app)

    return app
