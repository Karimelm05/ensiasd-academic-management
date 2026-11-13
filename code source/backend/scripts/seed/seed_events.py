"""
Seed Event Data for Phase 6
Creates sample events including exams, TP sessions, conferences, workshops, and ceremonies
"""
import sys
from pathlib import Path
from datetime import datetime, date, time, timedelta

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import (
    Event, 
    AcademicSession,
    ModuleElement
)


def seed_events(config_name: str | None = None):
    """
    Create sample events of different types
    """
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding events...")
        
        # Get active academic session
        current_session = AcademicSession.query.filter_by(is_active=True).first()
        if not current_session:
            print("Warning: No active academic session found. Using first available...")
            current_session = AcademicSession.query.first()
            if not current_session:
                print("Error: No academic sessions found. Please run seed_academic_session.py first.")
                return []
        
        # Get some module elements for exams and TP sessions
        module_elements = ModuleElement.query.limit(5).all()
        
        # Calculate dates relative to current session
        base_date = current_session.start_date if current_session.start_date else date.today()
        
        # Sample events to create
        events_data = [
        # ===== EXAMS =====
        {
            'name': 'Final Exam - Introduction to Programming',
            'type': 'exam',
            'status': 'scheduled',
            'date': base_date + timedelta(days=90),
        },
        {
            'name': 'Midterm Exam - Database Systems',
            'type': 'exam',
            'status': 'scheduled',
            'date': base_date + timedelta(days=45),
        },
        {
            'name': 'Final Exam - Data Structures',
            'type': 'exam',
            'status': 'draft',
            'date': base_date + timedelta(days=95),
        },
        
        # ===== TP SESSIONS =====
        {
            'name': 'TP: Web Development - REST APIs',
            'type': 'tp_session',
            'status': 'scheduled',
            'date': base_date + timedelta(days=30),
        },
        {
            'name': 'TP: Machine Learning - Neural Networks',
            'type': 'tp_session',
            'status': 'scheduled',
            'date': base_date + timedelta(days=60),
        },
        
        # ===== CONFERENCES =====
        {
            'name': 'AI in Education: Future Trends',
            'type': 'conference',
            'status': 'scheduled',
            'date': base_date + timedelta(days=20),
        },
        {
            'name': 'Industry Panel: Software Engineering Careers',
            'type': 'conference',
            'status': 'scheduled',
            'date': base_date + timedelta(days=35),
        },
        {
            'name': 'Research Symposium: Computer Vision',
            'type': 'conference',
            'status': 'draft',
            'date': base_date + timedelta(days=75),
        },
        
        # ===== WORKSHOPS =====
        {
            'name': 'Workshop: Git & GitHub for Beginners',
            'type': 'workshop',
            'status': 'scheduled',
            'date': base_date + timedelta(days=10),
        },
        {
            'name': 'Workshop: Docker & Containerization',
            'type': 'workshop',
            'status': 'scheduled',
            'date': base_date + timedelta(days=50),
        },
        {
            'name': 'Workshop: Academic Writing & Research Methods',
            'type': 'workshop',
            'status': 'draft',
            'date': base_date + timedelta(days=70),
        },
        
        # ===== CEREMONIES =====
        {
            'name': 'Fall Semester Opening Ceremony',
            'type': 'ceremony',
            'status': 'completed',
            'date': base_date,
        },
        {
            'name': 'Academic Excellence Awards Ceremony',
            'type': 'ceremony',
            'status': 'scheduled',
            'date': base_date + timedelta(days=100),
        },
        {
            'name': 'Graduation Ceremony 2024',
            'type': 'ceremony',
            'status': 'draft',
            'date': base_date + timedelta(days=270),
        },
    ]
    
        # Create events
        created_events = []
        for event_data in events_data:
            # Check if event already exists
            existing_event = Event.query.filter_by(name=event_data['name']).first()
            if existing_event:
                print(f"  ✓ Event already exists: {event_data['name']}")
                created_events.append(existing_event)
                continue
            
            # Create new event
            event = Event(**event_data)
            db.session.add(event)
            created_events.append(event)
            print(f"  + Created event: {event_data['name']} ({event_data['type']})")
        
        db.session.commit()
        print(f"✓ Successfully seeded {len(created_events)} events")
        
        return created_events


if __name__ == '__main__':
    app = create_app('development')
    with app.app_context():
        seed_events()
