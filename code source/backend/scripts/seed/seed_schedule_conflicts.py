"""Seed schedule conflicts (sample)."""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import Schedule, ScheduleConflict


def seed_schedule_conflicts(config_name: str | None = None):
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding schedule conflicts...")
        schedules = Schedule.query.all()
        if not schedules:
            print("  No schedules found — run schedule seeder first.")
            return

        created = 0
        conflict_types = ['professor_double_booking', 'classroom_double_booking', 'student_group_conflict', 'professor_unavailable']
        severities = ['critical', 'warning', 'info']
        statuses = ['pending', 'auto_resolved', 'manually_resolved']
        
        # Create conflicts for some schedules
        for idx, schedule in enumerate(schedules[:15]):  # First 15 schedules
            if idx % 2 == 0:  # Every other schedule has a conflict
                conflict_type = conflict_types[idx % len(conflict_types)]
                existing = ScheduleConflict.query.filter_by(
                    schedule_id=schedule.id,
                    conflict_type=conflict_type
                ).first()
                if existing:
                    continue

                conflict = ScheduleConflict(
                    schedule_id=schedule.id,
                    conflict_type=conflict_type,
                    severity=severities[idx % len(severities)],
                    resolution_status=statuses[idx % len(statuses)],
                    description=f"Sample conflict for schedule {schedule.id}"
                )
                db.session.add(conflict)
                created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} schedule conflicts")
        else:
            print("  ○ All conflicts already exist")


if __name__ == '__main__':
    seed_schedule_conflicts()
