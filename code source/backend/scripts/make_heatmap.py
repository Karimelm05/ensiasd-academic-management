"""
Generate Room Occupancy Heatmap
Saves the occupancy heatmap to docs/images/occupancy_heatmap.png
"""
import sys
import os

# Ensure backend directory is in sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

repo_root = os.path.abspath(os.path.join(backend_dir, '..', '..'))
default_output = os.path.join(repo_root, 'docs', 'images', 'occupancy_heatmap.png')

from app import create_app
from app.services.analytics_service import build_schedule_dataframe, generate_occupancy_heatmap


def main():
    output_path = sys.argv[1] if len(sys.argv) > 1 else default_output
    config_name = os.getenv('FLASK_CONFIG') or 'default'
    app = create_app(config_name)
    with app.app_context():
        df = build_schedule_dataframe()
        if df.empty or df['room'].isna().all():
            sys.exit("No scheduled session with a room: heatmap not written.")
        saved_path = generate_occupancy_heatmap(output_path, df=df)
        print(f"Occupancy heatmap successfully saved to: {saved_path}")


if __name__ == '__main__':
    main()
