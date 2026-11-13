"""Seed enrollments for students into module elements."""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import Student, ModuleElement, AcademicSession, Enrollment


def seed_enrollments(config_name: str | None = None):
    app = create_app(config_name or 'development')
    with app.app_context():
        print("Seeding enrollments...")
        students = Student.query.all()
        module_elements = ModuleElement.query.all()
        session = AcademicSession.query.filter_by(is_active=True).first()
        
        if not students or not module_elements or not session:
            print("  Need students, module elements and an active academic session.")
            return

        created = 0
        statuses = ['enrolled', 'dropped', 'completed', 'in-progress']
        
        # Each student enrolls in 2-3 module elements
        for idx, student in enumerate(students[:20]):  # First 20 students
            for me_idx, me in enumerate(module_elements[:3]):  # Max 3 elements per student
                status = statuses[(idx + me_idx) % len(statuses)]
                existing = Enrollment.query.filter_by(
                    student_id=student.id,
                    module_element_id=me.id,
                    academic_session_id=session.id
                ).first()
                if existing:
                    continue

                enroll = Enrollment(
                    student_id=student.id,
                    module_element_id=me.id,
                    academic_session_id=session.id,
                    status=status
                )
                db.session.add(enroll)
                created += 1
        
        if created:
            db.session.commit()
            print(f"  ✓ Created {created} enrollments")
        else:
            print("  ○ All enrollments already exist")


if __name__ == '__main__':
    seed_enrollments()
