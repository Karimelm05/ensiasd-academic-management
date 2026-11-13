"""Seed events, event schedules and notifications."""

import sys
from pathlib import Path
from datetime import date, time as dt_time

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import Event, EventSchedule, Classroom, Professor, Notification, User


def parse_time_slot(time_str):
    """Parse '09:00-11:00' to (start_time, end_time)"""
    start, end = time_str.split('-')
    start_hour, start_min = map(int, start.strip().split(':'))
    end_hour, end_min = map(int, end.strip().split(':'))
    return dt_time(start_hour, start_min), dt_time(end_hour, end_min)


def seed_events_and_notifications(config_name: str | None = None):
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding events and notifications...")

        rooms = Classroom.query.all()
        profs = Professor.query.all()
        users = User.query.all()
        
        if not rooms or not profs or not users:
            print("  Need classrooms, professors, and users for events and notifications.")
            return

        # Create 10+ events
        event_types = ['orientation', 'exam', 'workshop', 'conference', 'meeting', 'seminar', 'defense']
        statuses = ['planned', 'ongoing', 'completed', 'cancelled']
        
        from datetime import timedelta
        base_date = date.today()
        
        created_events = 0
        for idx in range(12):
            event_name = f"Event {idx+1}"
            existing = Event.query.filter_by(name=event_name).first()
            if existing:
                continue
            
            ev = Event(
                name=event_name,
                type=event_types[idx % len(event_types)],
                date=base_date + timedelta(days=idx),
                status=statuses[idx % len(statuses)]
            )
            db.session.add(ev)
            created_events += 1
        
        if created_events:
            db.session.commit()
            print(f"  ✓ Created {created_events} events")

        # Create event schedules for events
        created_schedules = 0
        events = Event.query.all()
        time_slots = ['09:00-11:00', '11:00-13:00', '14:00-16:00', '16:00-18:00']
        
        for idx, ev in enumerate(events[:12]):
            es = EventSchedule.query.filter_by(event_id=ev.id).first()
            if es:
                continue
            
            time_slot = time_slots[idx % len(time_slots)]
            start_time, end_time = parse_time_slot(time_slot)
            
            es = EventSchedule(
                event_id=ev.id,
                date=ev.date,
                start_time=start_time,
                end_time=end_time,
                time=time_slot,
                room_id=rooms[idx % len(rooms)].id,
                supervisor_id=profs[idx % len(profs)].id,
                capacity_needed=50,
                registered_count=0,
                blocks_regular_schedule=False
            )
            db.session.add(es)
            created_schedules += 1
        
        if created_schedules:
            db.session.commit()
            print(f"  ✓ Created {created_schedules} event schedules")

        # Create notifications for all users
        created_notifs = 0
        notification_types = ['info', 'warning', 'error', 'success']
        notification_titles = [
            'Welcome', 'Schedule Updated', 'Grade Available', 'Exam Notice',
            'Course Cancelled', 'Room Change', 'Professor Change', 'Assignment Due'
        ]
        
        for user_idx, user in enumerate(users[:20]):  # First 20 users
            for notif_idx, title in enumerate(notification_titles[:3]):  # 3 notifications per user
                existing = Notification.query.filter_by(
                    user_id=user.id,
                    title=f"{title}_{notif_idx}"
                ).first()
                if existing:
                    continue
                
                notif = Notification(
                    user_id=user.id,
                    title=f"{title}_{notif_idx}",
                    type=notification_types[(user_idx + notif_idx) % len(notification_types)],
                    is_read=(notif_idx % 2 == 0)
                )
                db.session.add(notif)
                created_notifs += 1
        
        if created_notifs:
            db.session.commit()
            print(f"  ✓ Created {created_notifs} notifications")
        
        if created_events == 0 and created_schedules == 0 and created_notifs == 0:
            print("  ○ All events, schedules and notifications already exist")


if __name__ == '__main__':
    seed_events_and_notifications()
