"""Seed professor availabilities."""

import sys
from pathlib import Path
from datetime import date, time

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import Professor, ProfessorAvailability


def seed_professor_availabilities(config_name: str | None = None):
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding professor availabilities...")
        professors = Professor.query.all()
        if not professors:
            print("  No professors found — run admin seeder first.")
            return

        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        times = [
            (time(8, 0), time(10, 0)),
            (time(10, 0), time(12, 0)),
            (time(13, 0), time(15, 0)),
            (time(15, 0), time(17, 0)),
        ]
        
        created = 0
        for prof in professors:
            # Create 3-4 availabilities per professor
            for day_idx, day in enumerate(days):
                if day_idx >= 3:  # Max 3 days per professor
                    break
                    
                start_t, end_t = times[day_idx % len(times)]
                existing = ProfessorAvailability.query.filter_by(
                    professor_id=prof.id,
                    day_of_week=day
                ).first()
                if existing:
                    continue
                
                avail = ProfessorAvailability(
                    professor_id=prof.id,
                    day_of_week=day,
                    start_time=start_t,
                    end_time=end_t,
                    is_available=True,
                    reason=None,
                )
                db.session.add(avail)
                created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} professor availabilities")
        else:
            print("  ○ All availabilities already exist")


if __name__ == '__main__':
    seed_professor_availabilities()
