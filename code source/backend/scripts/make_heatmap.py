"""
Generate Room Occupancy Heatmap
Saves the occupancy heatmap to docs/images/occupancy_heatmap.png
"""
import sys
import os
import socket

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

repo_root = os.path.abspath(os.path.join(backend_dir, '..', '..'))
default_output = os.path.join(repo_root, 'docs', 'images', 'occupancy_heatmap.png')

# If no specific database configuration is provided, check if MySQL is running locally
if not os.getenv('DEV_DATABASE_URL') and not os.getenv('DATABASE_URL') and not os.getenv('FLASK_CONFIG'):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    try:
        s.connect(('127.0.0.1', 3306))
        s.close()
    except Exception:
        os.environ['FLASK_CONFIG'] = 'testing'
        os.environ['TEST_DATABASE_URL'] = 'sqlite:///:memory:'

from app import create_app, db
from app.services.analytics_service import generate_occupancy_heatmap


def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else default_output
    config_name = os.getenv('FLASK_CONFIG') or 'default'
    app = create_app(config_name)
    with app.app_context():
        if config_name == 'testing':
            db.create_all()
        saved_path = generate_occupancy_heatmap(output_path)
        print(f"Occupancy heatmap successfully saved to: {saved_path}")


if __name__ == '__main__':
    main()
