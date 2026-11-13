"""
Test script for Advanced Timetable Generator
"""
import sys
import os

# Add the parent directory to the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app, db
from app.models import (
    TimetableGenerationRequest,
    TimetableGenerationDetailLog,
    AcademicSession,
    Major,
    Schedule
)
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
import json

def test_generation():
    """Test the advanced timetable generator"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*80)
        print("TESTING ADVANCED TIMETABLE GENERATOR")
        print("="*80 + "\n")
        
        # Get the first active academic session
        session = db.session.query(AcademicSession).filter_by(is_active=True).first()
        
        if not session:
            print("[OK] No active academic session found!")
            return
        
        print(f"[OK] Using academic session: {session.name} (ID: {session.id})")
        
        # Get all majors
        majors = db.session.query(Major).all()
        
        if not majors:
            print("[OK] No majors found!")
            return
        
        print(f"[OK] Found {len(majors)} majors:")
        for major in majors:
            print(f"   - {major.name} (ID: {major.id})")
        
        # Use first major for testing
        major_ids = [majors[0].id] if majors else []
        
        print(f"\n[OK] Testing with major: {majors[0].name}")
        
        # Delete any existing test generation requests
        existing_requests = db.session.query(TimetableGenerationRequest).filter(
            TimetableGenerationRequest.generation_id.like('test_%')
        ).all()
        
        if existing_requests:
            print(f"\n[!][OK]  Found {len(existing_requests)} existing test requests")
            for req in existing_requests:
                # Delete associated logs first
                db.session.query(TimetableGenerationDetailLog).filter_by(
                    generation_request_id=req.id
                ).delete()
                # Delete associated schedules
                db.session.query(Schedule).filter_by(
                    generation_id=req.generation_id
                ).delete()
                db.session.delete(req)
            db.session.commit()
            print("[OK] Deleted existing test requests, logs, and schedules")
        
        # Create a test generation request
        gen_request = TimetableGenerationRequest(
            generation_id=f'test_advanced_gen_{session.id}',
            academic_session_id=session.id,
            selected_majors=json.dumps(major_ids),
            generation_mode='complete',
            algorithm_choice='or_tools_advanced',
            priority_mode='balanced',
            status='queued'
        )
        
        db.session.add(gen_request)
        db.session.commit()
        
        print(f"\n[OK] Created generation request (ID: {gen_request.id})")
        print(f"  Generation ID: {gen_request.generation_id}")
        
        # Run the generation
        print(f"\n{'='*80}")
        print("STARTING GENERATION")
        print("="*80 + "\n")
        
        try:
            generator = AdvancedTimetableGenerator(gen_request.id)
            result = generator.generate()
            
            print(f"\n{'='*80}")
            print("GENERATION RESULTS")
            print("="*80)
            print(f"\n[OK] Status: {result['status']}")
            print(f"[OK] Schedules Created: {result['schedules_created']}")
            print(f"[OK] Conflicts: {result['conflicts']}")
            print(f"[OK] Success Rate: {result['success_rate']:.1f}%")
            print(f"[OK] Duration: {result['duration']:.2f} seconds")
            
            # Verify schedules were created
            schedules = db.session.query(Schedule).filter_by(
                generation_id=gen_request.generation_id
            ).all()
            
            print(f"\n[CALENDAR] SCHEDULE SUMMARY:")
            print(f"   Total schedules in database: {len(schedules)}")
            
            # Group by session type
            by_type = {}
            for sched in schedules:
                by_type[sched.session_type] = by_type.get(sched.session_type, 0) + 1
            
            for stype, count in by_type.items():
                print(f"   - {stype}: {count}")
            
            # Group by day
            by_day = {}
            for sched in schedules:
                day = sched.date.strftime('%A') if sched.date else 'Unknown'
                by_day[day] = by_day.get(day, 0) + 1
            
            print(f"\n[DATE] BY DAY:")
            for day, count in sorted(by_day.items()):
                print(f"   - {day}: {count}")
            
            print(f"\n{'='*80}\n")
            
            return True
            
        except Exception as e:
            print(f"\n[OK] GENERATION FAILED!")
            print(f"Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == '__main__':
    success = test_generation()
    sys.exit(0 if success else 1)
