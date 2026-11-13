"""Fix existing schedules to add group_name field"""
import sys
sys.path.insert(0, 'D:/Education/ENSIASD/S7/Python/Project/backend')

from app import create_app, db
from app.models import Schedule, ProfessorModuleElement

app = create_app()
with app.app_context():
    schedules = Schedule.query.filter_by(group_name=None).all()
    print(f'Schedules without group_name: {len(schedules)}')
    
    updated = 0
    for s in schedules:
        if s.professor_module_element_id:
            pme = ProfessorModuleElement.query.get(s.professor_module_element_id)
            if pme and pme.module_element and pme.module_element.major:
                s.group_name = pme.module_element.major.name
                updated += 1
    
    db.session.commit()
    print(f'Updated {updated} schedules with group names')
