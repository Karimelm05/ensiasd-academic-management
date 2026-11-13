from datetime import date, timedelta
import os
import sys

# Ensure backend directory is on sys.path when running this script directly
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from app import create_app, db
from app.models import AcademicSession


DEFAULT_NAME = 'Default Academic Session'


def seed_academic_session(config_name: str | None = None):
    """Create 10+ academic sessions for testing."""
    cfg = config_name or os.getenv('FLASK_CONFIG') or 'default'
    app = create_app(cfg)

    with app.app_context():
        print("Seeding academic sessions...")
        
        # Create 10+ sessions
        sessions_data = [
            ("Autumn 2024", "2024-2025", date(2024, 9, 1), date(2024, 12, 31), True),
            ("Spring 2025", "2024-2025", date(2025, 1, 1), date(2025, 5, 31), False),
            ("Summer 2025", "2025-2026", date(2025, 6, 1), date(2025, 8, 31), False),
            ("Autumn 2025", "2025-2026", date(2025, 9, 1), date(2025, 12, 31), False),
            ("Spring 2026", "2025-2026", date(2026, 1, 1), date(2026, 5, 31), False),
            ("Summer 2026", "2026-2027", date(2026, 6, 1), date(2026, 8, 31), False),
            ("Autumn 2026", "2026-2027", date(2026, 9, 1), date(2026, 12, 31), False),
            ("Spring 2027", "2026-2027", date(2027, 1, 1), date(2027, 5, 31), False),
            ("Summer 2027", "2027-2028", date(2027, 6, 1), date(2027, 8, 31), False),
            ("Autumn 2027", "2027-2028", date(2027, 9, 1), date(2027, 12, 31), False),
            ("Spring 2028", "2027-2028", date(2028, 1, 1), date(2028, 5, 31), False),
        ]
        
        created = 0
        for name, year, start, end, active in sessions_data:
            existing = AcademicSession.query.filter_by(name=name).first()
            if existing:
                print(f"  ○ Academic session already exists: {name}")
                continue
            
            session = AcademicSession(
                name=name,
                academic_year=year,
                start_date=start,
                end_date=end,
                is_active=active
            )
            db.session.add(session)
            created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} academic sessions")
        else:
            print("  ○ All academic sessions already exist")


if __name__ == '__main__':
    seed_academic_session()
