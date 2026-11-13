"""Master seeder that groups all individual seeders.

Usage:
    python seed_all.py
    or import and call `seed_all()` from `run.py` or other scripts.
"""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.seed.seed_academic_session import seed_academic_session
from scripts.seed.seed_professor_types import seed_professor_types
from scripts.seed.seed_admin_data import seed_data as seed_admin_data
from scripts.seed.seed_professor_availabilities import seed_professor_availabilities
from scripts.seed.seed_professor_assignments import seed_professor_assignments
from scripts.seed.seed_schedules import seed_schedules
from scripts.seed.seed_schedule_conflicts import seed_schedule_conflicts
from scripts.seed.seed_timetable_logs import seed_timetable_logs
from scripts.seed.seed_enrollments import seed_enrollments
from scripts.seed.seed_events_notifications import seed_events_and_notifications
from scripts.seed.seed_phase5_data import seed_phase5_data
from scripts.seed.seed_events import seed_events
from scripts.seed.seed_event_schedules import seed_event_schedules


def seed_all():
    """Run all seeders in a sensible order."""
    print("Running all seeders...")

    print("\n1) Academic session")
    seed_academic_session()

    print("\n2) Professor types")
    seed_professor_types()

    print("\n3) Admin/sample data")
    seed_admin_data()

    print("\n4) Professor availabilities")
    seed_professor_availabilities()

    print("\n5) Professor assignments")
    seed_professor_assignments()

    print("\n6) Schedules")
    seed_schedules()

    print("\n7) Schedule conflicts")
    seed_schedule_conflicts()

    print("\n8) Timetable logs")
    seed_timetable_logs()

    print("\n9) Enrollments")
    seed_enrollments()

    print("\n10) Events & notifications")
    seed_events_and_notifications()

    print("\n11) Phase 5: Scheduling constraints & timetable generation")
    seed_phase5_data()

    print("\n12) Phase 6: Events and event schedules")
    seed_events()
    seed_event_schedules()

    print("\nAll seeders finished.")


if __name__ == '__main__':
    seed_all()