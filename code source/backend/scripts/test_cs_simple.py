"""
Simple CS timetable test - just generate
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import TimetableGenerationRequest, AcademicSession, Major
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
import json
from datetime import date

def main():
    app = create_app('development')
    
    with app.app_context():
        print("\nFinding CS major and session...")
        session = AcademicSession.query.filter_by(is_active=True).first()
        major = Major.query.filter_by(name='Computer Science').first()
        
        if not session or not major:
            print("ERROR: Missing data. Run: python scripts/seed/seed_cs_major_test.py")
            return
        
        print(f"Session: {session.name}")
        print(f"Major: {major.name}")
        
        # Clean old requests using raw SQL
        print("\nCleaning old requests...")
        from app.models import TimetableGenerationDetailLog, Schedule
        db.session.query(TimetableGenerationDetailLog).delete()
        db.session.query(Schedule).delete()
        db.session.query(TimetableGenerationRequest).delete()
        db.session.commit()
        
        # Create request
        print("Creating generation request...")
        request = TimetableGenerationRequest(
            generation_id=f'test_cs_{date.today().isoformat()}',
            academic_session_id=session.id,
            selected_majors=json.dumps([major.id]),
            generation_mode='full_generation',
            priority_mode='minimize_conflicts',
            status='pending'
        )
        db.session.add(request)
        db.session.commit()
        
        print(f"Request ID: {request.id}")
        
        # Generate
        print("\nStarting generation...")
        print("(This may take a few seconds...)\n")
        
        generator = AdvancedTimetableGenerator(request.id)
        result = generator.generate()
        
        print("\nDone!")
        print(f"Result: {result}")

if __name__ == '__main__':
    main()
