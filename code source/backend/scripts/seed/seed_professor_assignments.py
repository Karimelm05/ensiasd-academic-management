"""Seed professor-module-element assignments."""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import Professor, ModuleElement, ProfessorModuleElement


def seed_professor_assignments(config_name: str | None = None):
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding professor assignments...")
        professors = Professor.query.all()
        module_elements = ModuleElement.query.all()
        
        if not professors or not module_elements:
            print("  Need at least one professor and one module element.")
            return

        created = 0
        assignment_types = ['cours', 'td', 'tp']
        
        # Create assignments: each professor teaches some module elements
        for idx, prof in enumerate(professors[:15]):  # Limit to first 15 professors
            for me_idx, me in enumerate(module_elements):
                if me_idx >= 2:  # Each professor teaches up to 2 module elements
                    break
                
                asgn_type = assignment_types[(idx + me_idx) % len(assignment_types)]
                existing = ProfessorModuleElement.query.filter_by(
                    professor_id=prof.id,
                    module_element_id=me.id,
                    type=asgn_type
                ).first()
                if existing:
                    continue

                assign = ProfessorModuleElement(
                    module_element_id=me.id,
                    professor_id=prof.id,
                    type=asgn_type
                )
                db.session.add(assign)
                created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} professor assignments")
        else:
            print("  ○ All assignments already exist")


if __name__ == '__main__':
    seed_professor_assignments()
