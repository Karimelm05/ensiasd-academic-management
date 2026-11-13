"""
Seed Event Schedule Data for Phase 6
Creates sample event schedules for the events created in seed_events.py
"""
import sys
from pathlib import Path

# Add the parent directory to the path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from datetime import datetime, date, time, timedelta
from app import create_app, db
from app.models import (
    Event,
    EventSchedule,
    Classroom,
    Professor
)


def seed_event_schedules(config_name: str | None = None):
    """
    Create sample event schedules for events
    """
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding event schedules...")
        
        # Get events
        events = Event.query.all()
        if not events:
            print("Warning: No events found. Please run seed_events.py first.")
            return []
        
        # Get classrooms and professors
        classrooms = Classroom.query.limit(10).all()
        professors = Professor.query.limit(5).all()
        
        if not classrooms:
            print("Warning: No classrooms found. Cannot create event schedules.")
            return []
        
        if not professors:
            print("Warning: No professors found. Cannot create event schedules.")
            return []
        
        # Sample event schedules
        # We'll create schedules for the next 2 weeks
        today = date.today()
        
        schedules_data = []
        
        # Generate schedules for each event
        for idx, event in enumerate(events):
            # Determine number of sessions based on event type
            num_sessions = 1  # Default for exams, ceremonies
            
            if event.type == 'tp_session':
                num_sessions = 3  # TP sessions have multiple sessions
            elif event.type == 'workshop':
                num_sessions = 2  # Workshops typically have 2 sessions
            elif event.type == 'conference':
                num_sessions = 1  # Conferences are single session
            
            # Create sessions for this event
            for session_num in range(num_sessions):
                # Calculate date (spread across next 2 weeks)
                days_offset = (idx * 2) + session_num  # Spread events out
                event_date = today + timedelta(days=days_offset)
                
                # Determine time based on event type
                if event.type == 'exam':
                    start_time = time(14, 0)  # Exams at 2 PM
                    end_time = time(16, 0)    # 2 hour exams
                    capacity_needed = 50
                    blocks_regular = True
                elif event.type == 'tp_session':
                    start_time = time(8, 0)   # TP sessions in morning
                    end_time = time(10, 0)    # 2 hour sessions
                    capacity_needed = 30
                    blocks_regular = True
                elif event.type == 'conference':
                    start_time = time(10, 0)  # Conferences at 10 AM
                    end_time = time(12, 0)    # 2 hour conferences
                    capacity_needed = 100
                    blocks_regular = False
                elif event.type == 'workshop':
                    start_time = time(14, 0)  # Workshops at 2 PM
                    end_time = time(17, 0)    # 3 hour workshops
                    capacity_needed = 25
                    blocks_regular = False
                else:  # ceremony
                    start_time = time(9, 0)   # Ceremonies at 9 AM
                    end_time = time(11, 0)    # 2 hour ceremonies
                    capacity_needed = 200
                    blocks_regular = True
                
                # Select classroom based on capacity
                suitable_classroom = None
                for classroom in classrooms:
                    if classroom.capacity >= capacity_needed:
                        suitable_classroom = classroom
                        break
                
                if not suitable_classroom:
                    suitable_classroom = classrooms[0]  # Fallback to first classroom
                
                # Select supervisor
                supervisor = professors[idx % len(professors)]
                
                # Create schedule data
                schedule_data = {
                    'event_id': event.id,
                    'date': event_date,
                    'start_time': start_time,
                    'end_time': end_time,
                    'time': f'{start_time.strftime("%H:%M")} - {end_time.strftime("%H:%M")}',
                    'room_id': suitable_classroom.id,
                    'supervisor_id': supervisor.id,
                    'capacity_needed': capacity_needed,
                    'registered_count': 0,  # Start with 0 registrations
                    'blocks_regular_schedule': blocks_regular
                }
                
                schedules_data.append(schedule_data)
        
        # Create event schedules
        created_schedules = []
        for schedule_data in schedules_data:
            # Check if schedule already exists
            existing_schedule = EventSchedule.query.filter_by(
                event_id=schedule_data['event_id'],
                date=schedule_data['date'],
                start_time=schedule_data['start_time']
            ).first()
            
            if existing_schedule:
                event = Event.query.get(schedule_data['event_id'])
                print(f"  ✓ Schedule already exists: {event.name} on {schedule_data['date']}")
                created_schedules.append(existing_schedule)
                continue
            
            # Create new schedule
            schedule = EventSchedule(**schedule_data)
            db.session.add(schedule)
            created_schedules.append(schedule)
            
            event = Event.query.get(schedule_data['event_id'])
            classroom = Classroom.query.get(schedule_data['room_id'])
            print(f"  + Created schedule: {event.name} on {schedule_data['date']} "
                  f"at {schedule_data['start_time']} in {classroom.name}")
        
        db.session.commit()
        print(f"✓ Successfully seeded {len(created_schedules)} event schedules")
        
        return created_schedules


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        seed_event_schedules()
