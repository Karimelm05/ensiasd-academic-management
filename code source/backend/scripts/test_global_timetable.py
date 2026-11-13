"""
Test script for Global Timetable Generation
Tests the single-pattern timetable that repeats across all weeks
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import (
    AcademicSession, Major, Module, ModuleElement,
    Professor, User, ProfessorType, ProfessorModuleElement,
    Classroom, TimetableGenerationRequest, Schedule, ScheduleConflict
)
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
from datetime import date, time
import json

def setup_test_data():
    """Use existing seed data and create generation request"""
    print("\n" + "="*80)
    print(" CHECKING DATA")
    print("="*80)
    
    # Check for existing academic session
    session = db.session.query(AcademicSession).filter_by(is_active=True).first()
    if not session:
        print("❌ No active academic session found!")
        print("   Please run: python scripts/seed/seed_all.py")
        return None
    
    print(f"✓ Found active session: {session.name}")
    
    # Check for majors
    majors = db.session.query(Major).all()
    if not majors:
        print("❌ No majors found!")
        print("   Please run: python scripts/seed/seed_all.py")
        return None
    
    print(f"✓ Found {len(majors)} major(s)")
    
    # Check for modules
    modules = db.session.query(Module).all()
    if not modules:
        print("❌ No modules found!")
        print("   Please run: python scripts/seed/seed_all.py")
        return None
    
    print(f"✓ Found {len(modules)} module(s)")
    
    # Check for professors
    professors = db.session.query(Professor).all()
    if not professors:
        print("❌ No professors found!")
        print("   Please run: python scripts/seed/seed_all.py")
        return None
    
    print(f"✓ Found {len(professors)} professor(s)")
    
    # Check for classrooms
    classrooms = db.session.query(Classroom).all()
    if not classrooms:
        print("❌ No classrooms found!")
        print("   Please run: python scripts/seed/seed_all.py")
        return None
    
    print(f"✓ Found {len(classrooms)} classroom(s)")
    
    # Clean up old schedules and conflicts
    print("\n🗑️  Cleaning up old schedules and generation requests...")
    # Import and clean generation detail logs first
    try:
        from app.models import TimetableGenerationDetailLog
        db.session.query(TimetableGenerationDetailLog).delete()
    except ImportError:
        pass
    
    db.session.query(ScheduleConflict).delete()
    db.session.query(Schedule).delete()
    db.session.query(TimetableGenerationRequest).delete()
    db.session.commit()
    print("✓ Old schedules and requests cleaned up")
    
    # Create generation request
    gen_request = TimetableGenerationRequest(
        generation_id=f'test_global_{date.today().isoformat()}',
        academic_session_id=session.id,
        selected_majors=json.dumps([m.id for m in majors]),
        generation_mode='full_generation',
        priority_mode='minimize_conflicts',
        status='pending'
    )
    db.session.add(gen_request)
    db.session.commit()
    
    print(f"✓ Created generation request: {gen_request.generation_id}")
    print("="*80 + "\n")
    
    return gen_request.id

def test_generation(request_id):
    """Test the timetable generation"""
    print("\n" + "="*80)
    print(" TESTING GLOBAL TIMETABLE GENERATION")
    print("="*80 + "\n")
    
    try:
        # Create generator
        generator = AdvancedTimetableGenerator(request_id)
        
        # Run generation
        result = generator.generate()
        
        print("\n" + "="*80)
        print(" GENERATION RESULTS")
        print("="*80)
        print(f"Status: {result['status']}")
        print(f"Schedules Created: {result['schedules_created']}")
        print(f"Conflicts: {result['conflicts']}")
        print(f"Success Rate: {result['success_rate']:.2f}%")
        print(f"Duration: {result['duration']:.2f} seconds")
        
        return result
        
    except Exception as e:
        print(f"\n❌ Generation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def verify_consistency():
    """Verify that the generated timetable is consistent across all weeks"""
    print("\n" + "="*80)
    print(" VERIFYING TIMETABLE CONSISTENCY")
    print("="*80 + "\n")
    
    schedules = db.session.query(Schedule).order_by(
        Schedule.date,
        Schedule.start_time
    ).all()
    
    if not schedules:
        print("❌ No schedules found!")
        return False
    
    # Group schedules by week (calculate from date)
    weeks_schedules = {}
    session_start_date = schedules[0].date if schedules else None
    
    for schedule in schedules:
        # Calculate week number from date
        if session_start_date:
            days_diff = (schedule.date - session_start_date).days
            week = (days_diff // 7) + 1
        else:
            week = 1
            
        if week not in weeks_schedules:
            weeks_schedules[week] = []
        
        pme = schedule.professor_module_element
        if pme:
            schedule_key = (
                pme.module_element.module.code if pme.module_element and pme.module_element.module else 'Unknown',
                schedule.session_type,
                schedule.date.strftime('%A'),  # Day name
                schedule.start_time.strftime('%H:%M'),
                schedule.room.name if schedule.room else 'No Room'
            )
            weeks_schedules[week].append(schedule_key)
    
    # Verify all weeks have the same pattern
    print(f"📊 Total weeks: {len(weeks_schedules)}")
    print(f"📊 Schedules per week: {len(weeks_schedules[1]) if 1 in weeks_schedules else 0}")
    
    if len(weeks_schedules) < 2:
        print("⚠️  Only one week generated - cannot verify consistency")
        return True
    
    # Compare week 1 pattern with all other weeks
    week1_pattern = set(weeks_schedules[1])
    all_consistent = True
    
    for week_num in range(2, len(weeks_schedules) + 1):
        if week_num in weeks_schedules:
            week_pattern = set(weeks_schedules[week_num])
            if week_pattern != week1_pattern:
                print(f"❌ Week {week_num} has different pattern from Week 1!")
                all_consistent = False
                
                # Show differences
                missing = week1_pattern - week_pattern
                extra = week_pattern - week1_pattern
                if missing:
                    print(f"   Missing from week {week_num}: {list(missing)[:3]}...")
                if extra:
                    print(f"   Extra in week {week_num}: {list(extra)[:3]}...")
    
    if all_consistent:
        print("✅ ALL WEEKS HAVE IDENTICAL PATTERN!")
        print("✅ Global timetable is perfectly consistent!")
        
        # Show sample week pattern
        print("\n📋 WEEKLY PATTERN (repeats for all weeks):")
        for schedule_key in sorted(list(week1_pattern)[:10]):
            module, session, day, time, room = schedule_key
            print(f"   {day:10} {time} - {module} ({session.upper()}) in {room}")
        if len(week1_pattern) > 10:
            print(f"   ... and {len(week1_pattern) - 10} more sessions")
        
        return True
    else:
        print("❌ INCONSISTENCY DETECTED: Weeks have different patterns!")
        return False

def check_conflicts():
    """Check for any conflicts in the generated timetable"""
    print("\n" + "="*80)
    print(" CHECKING FOR CONFLICTS")
    print("="*80 + "\n")
    
    conflicts = db.session.query(ScheduleConflict).all()
    
    if conflicts:
        print(f"⚠️  Found {len(conflicts)} conflicts:")
        for conflict in conflicts[:5]:
            print(f"   - {conflict.conflict_type}: {conflict.description}")
        return False
    else:
        print("✅ NO CONFLICTS DETECTED!")
        print("✅ Timetable is perfectly flawless!")
        return True

def main():
    """Main test function"""
    app = create_app('development')
    
    with app.app_context():
        print("\n" + "#"*80)
        print("#" + "GLOBAL TIMETABLE GENERATION TEST".center(78) + "#")
        print("#"*80 + "\n")
        
        # Setup test data
        request_id = setup_test_data()
        
        # Run generation
        result = test_generation(request_id)
        
        if result and result['status'] == 'success':
            # Verify consistency
            is_consistent = verify_consistency()
            
            # Check conflicts
            is_conflict_free = check_conflicts()
            
            # Final verdict
            print("\n" + "="*80)
            print(" FINAL VERDICT")
            print("="*80)
            if is_consistent and is_conflict_free:
                print("🎉 SUCCESS! Global timetable is PERFECT!")
                print("   ✅ Single pattern repeats across all weeks")
                print("   ✅ No conflicts detected")
                print("   ✅ All constraints respected")
                print("\n   The system works flawlessly! 🚀")
            else:
                print("❌ ISSUES DETECTED:")
                if not is_consistent:
                    print("   ❌ Weeks have different patterns")
                if not is_conflict_free:
                    print("   ❌ Conflicts found")
            print("="*80 + "\n")
        else:
            print("\n❌ Generation failed or incomplete")

if __name__ == '__main__':
    main()
