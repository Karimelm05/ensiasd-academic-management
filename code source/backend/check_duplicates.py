from app import create_app, db
from app.models import Schedule, ProfessorModuleElement, Professor

app = create_app()

with app.app_context():
    # Check for professor ID 1
    professor_id = 1
    
    # Get all PME assignments
    pmes = db.session.query(ProfessorModuleElement).filter_by(professor_id=professor_id).all()
    pme_ids = [pme.id for pme in pmes]
    
    print(f"Professor {professor_id} has {len(pme_ids)} module element assignments: {pme_ids}")
    
    # Get all schedules
    schedules = db.session.query(Schedule).filter(
        Schedule.professor_module_element_id.in_(pme_ids),
        Schedule.status.in_(['published', 'confirmed'])
    ).all()
    
    print(f"\nTotal schedules: {len(schedules)}")
    
    # Check for duplicates based on date+time+type+room
    seen = {}
    duplicates = []
    
    for s in schedules:
        key = f"{s.date}_{s.start_time}_{s.session_type}_{s.room_id}_{s.professor_module_element_id}"
        if key in seen:
            duplicates.append((seen[key], s))
            print(f"DUPLICATE FOUND:")
            print(f"  Original: ID {seen[key].id} - {s.date} {s.start_time} {s.session_type} Room {s.room_id} PME {s.professor_module_element_id}")
            print(f"  Duplicate: ID {s.id} - {s.date} {s.start_time} {s.session_type} Room {s.room_id} PME {s.professor_module_element_id}")
        else:
            seen[key] = s
    
    print(f"\nFound {len(duplicates)} duplicate pairs")
    print(f"Unique schedules: {len(seen)}")
