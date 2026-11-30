"""Seed schedules for assigned professor-module-elements."""

import sys
from pathlib import Path
from datetime import date

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import ProfessorModuleElement, Classroom, Schedule


def seed_schedules(config_name: str | None = None):
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding schedules...")
        pmes = ProfessorModuleElement.query.all()
        rooms = Classroom.query.all()
        
        if not pmes or not rooms:
            print("  Need assignments and classrooms first.")
            return

        created = 0
        time_slots = ['09:00-11:00', '11:00-13:00', '14:00-16:00', '16:00-18:00']
        statuses = ['scheduled', 'published', 'completed', 'cancelled']
        
        from datetime import timedelta
        base_date = date.today()
        
        for idx, pme in enumerate(pmes[:20]):  # Schedule for first 20 assignments
            for slot_idx, time_slot in enumerate(time_slots[:2]):  # 2 time slots per assignment
                existing = Schedule.query.filter_by(
                    professor_module_element_id=pme.id,
                    time=time_slot
                ).first()
                if existing:
                    continue
                
                sched = Schedule(
                    date=base_date + timedelta(days=slot_idx),
                    time=time_slot,
                    session_type=pme.type,
                    professor_module_element_id=pme.id,
                    room_id=rooms[idx % len(rooms)].id,
                    status=statuses[slot_idx % len(statuses)]
                )
                db.session.add(sched)
                created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} schedules")
        else:
            print("  ○ All schedules already exist")


if __name__ == '__main__':
    seed_schedules()
