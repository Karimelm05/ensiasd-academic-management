"""Test script to check workload API functionality"""
from app import create_app, db
from app.models import Professor, User, ProfessorType

app = create_app()

with app.app_context():
    # Get all professors
    professors = Professor.query.all()
    print(f"\n=== Total professors in database: {len(professors)} ===\n")
    
    if len(professors) > 0:
        print("Sample professors:")
        for prof in professors[:5]:
            user_name = prof.user.name if prof.user else "No User"
            prof_type = prof.professor_type.name if prof.professor_type else "No Type"
            assignments_count = len(prof.assignments)
            print(f"  • {user_name}")
            print(f"    Type: {prof_type}")
            print(f"    Assignments: {assignments_count}")
            print()
    else:
        print("No professors found in database!")
