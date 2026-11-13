"""Debug script to check schedule data"""
import sys
sys.path.insert(0, 'D:\\Education\\ENSIASD\\S7\\Python\\Project\\backend')

from app import create_app, db
from app.models import Professor, Schedule, ProfessorModuleElement

app = create_app()

with app.app_context():
    # Check professors
    professors = Professor.query.all()
    print(f"Total professors: {len(professors)}")
    
    for prof in professors[:3]:  # Check first 3
        print(f"\n=== Professor {prof.id}: {prof.user.name if prof.user else 'No user'} ===")
        
        # Check PME assignments
        pmes = ProfessorModuleElement.query.filter_by(professor_id=prof.id).all()
        print(f"  ProfessorModuleElement assignments: {len(pmes)}")
        for pme in pmes[:3]:
            print(f"    PME ID: {pme.id}")
        
        # Check schedules
        if pmes:
            pme_ids = [pme.id for pme in pmes]
            schedules = Schedule.query.filter(Schedule.professor_module_element_id.in_(pme_ids)).all()
            print(f"  Total Schedules: {len(schedules)}")
            
            for sched in schedules[:3]:
                print(f"    Schedule ID: {sched.id}, Date: {sched.date}, Status: {sched.status}, PME_ID: {sched.professor_module_element_id}")
    
    # Check all schedules
    all_schedules = Schedule.query.all()
    print(f"\n=== Total Schedules in DB: {len(all_schedules)} ===")
    if all_schedules:
        print("First few schedules:")
        for sched in all_schedules[:5]:
            print(f"  ID: {sched.id}, Date: {sched.date}, Status: {sched.status}, PME_ID: {sched.professor_module_element_id}")
