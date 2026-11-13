"""
Test CS Major Complete Flow - Timetable Generation
Tests the full timetable generation with the seeded CS data
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import (
    Major, Module, ModuleElement, Professor,
    ProfessorModuleElement, Classroom, AcademicSession
)
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
from datetime import datetime, time
from collections import defaultdict
import json

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def verify_data():
    """Verify all required data exists"""
    print_section("📊 VERIFYING SEEDED DATA")
    
    # Check professors
    professors = Professor.query.all()
    print(f"\n✓ Professors: {len(professors)}")
    for prof in professors:
        assignments = ProfessorModuleElement.query.filter_by(professor_id=prof.id).all()
        print(f"  • {prof.user.name} ({prof.professor_type.name})")
        print(f"    - Max hours: {prof.professor_type.max_hours}h")
        print(f"    - Assignments: {len(assignments)}")
    
    # Check majors
    majors = Major.query.all()
    print(f"\n✓ Majors: {len(majors)}")
    for major in majors:
        modules = Module.query.filter_by(major_id=major.id).all()
        print(f"  • {major.name} ({len(modules)} modules)")
    
    # Check modules
    modules = Module.query.all()
    print(f"\n✓ Modules: {len(modules)}")
    for module in modules:
        elements = ModuleElement.query.filter_by(module_id=module.id).all()
        for elem in elements:
            assignments = ProfessorModuleElement.query.filter_by(module_element_id=elem.id).all()
            print(f"  • {module.code} - {module.name}")
            print(f"    Cours: {elem.cours_hours}h | TD: {elem.td_hours}h | TP: {elem.tp_hours}h")
            print(f"    Professors assigned: {len(assignments)}")
            for assign in assignments:
                print(f"      - {assign.type.upper()}: {assign.professor.user.name}")
    
    # Check classrooms
    classrooms = Classroom.query.all()
    print(f"\n✓ Classrooms: {len(classrooms)}")
    for room in classrooms:
        print(f"  • {room.name} (Capacity: {room.capacity})")
    
    # Check academic session
    session = AcademicSession.query.filter_by(is_active=True).first()
    if session:
        print(f"\n✓ Active Academic Session: {session.name}")
        print(f"  Start: {session.start_date}")
        print(f"  End: {session.end_date}")
    else:
        print("\n⚠️  WARNING: No active academic session found!")
    
    return len(professors) > 0 and len(modules) > 0 and len(classrooms) > 0

def test_global_timetable_generation():
    """Test global timetable generation for the CS major"""
    print_section("🚀 TESTING GLOBAL TIMETABLE GENERATION")
    
    # Get CS major
    major = Major.query.filter(Major.name.like('%Computer Science%')).first()
    if not major:
        print("❌ ERROR: CS major not found!")
        return
    
    print(f"\n📚 Generating timetable for: {major.name}")
    
    # Get academic session
    session = AcademicSession.query.filter_by(is_active=True).first()
    if not session:
        print("❌ ERROR: No active academic session found!")
        return
    
    print(f"📅 Academic Session: {session.name}")
    print(f"   {session.start_date} to {session.end_date}")
    
    # Import required models
    from app.models import TimetableGenerationRequest
    import uuid
    
    # Create a generation request
    generation_id = str(uuid.uuid4())
    gen_request = TimetableGenerationRequest(
        generation_id=generation_id,
        selected_majors=json.dumps([major.id]),
        academic_session_id=session.id,
        generation_mode='full_generation',
        algorithm_choice='or_tools',
        priority_mode='minimize_conflicts',
        status='queued',
        initiated_by_admin_id=None
    )
    db.session.add(gen_request)
    db.session.commit()
    
    print(f"📝 Created generation request: {generation_id}")
    
    # Create generator instance with the request ID
    generator = AdvancedTimetableGenerator(gen_request.id)
    
    # Generate timetable
    print("\n⏳ Generating timetable... (this may take a moment)")
    
    try:
        # Run the full generation pipeline
        generator.generate()
        
        print("\n" + "="*70)
        print("✅ TIMETABLE GENERATION COMPLETED!")
        print("="*70)
        
        # Get saved schedules from database (reload the request to get updated stats)
        db.session.refresh(gen_request)
        from app.models import Schedule
        schedules = Schedule.query.filter_by(generation_id=generation_id).all()
        
        print(f"\n📊 Generation Statistics:")
        print(f"   Status: {gen_request.status}")
        print(f"   Schedules created: {gen_request.total_schedules_created}")
        print(f"   Success rate: {gen_request.success_rate:.2f}%")
        print(f"   Generation time: {gen_request.generation_time_seconds:.2f}s")
        print(f"   Conflicts resolved: {gen_request.conflicts_resolved}")
        print(f"   Unresolved conflicts: {gen_request.unresolved_conflicts}")
        print(f"   Generation request ID: {gen_request.id}")
        
        # Display schedule summary by day
        if schedules:
            print_section("📅 SCHEDULE SUMMARY BY DAY")
            
            schedules_by_day = defaultdict(list)
            for schedule in schedules:
                # Determine day from date
                if schedule.date:
                    day = schedule.date.strftime('%A')
                    schedules_by_day[day].append(schedule)
            
            for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']:
                if day in schedules_by_day:
                    print(f"\n{day}: {len(schedules_by_day[day])} sessions")
                    for sched in sorted(schedules_by_day[day], key=lambda x: x.start_time if x.start_time else time(0, 0)):
                        pme = sched.professor_module_element
                        if pme:
                            module = pme.module_element.module
                            prof = pme.professor.user
                            room = sched.room
                            print(f"  {sched.start_time} - {sched.end_time}: "
                                  f"{module.code} {pme.type.upper()} - "
                                  f"{prof.name} - {room.name if room else 'No room'}")
        
        return {'success': True, 'schedules': schedules, 'generation_id': generation_id, 'request': gen_request}
        
    except Exception as e:
        print(f"\n❌ ERROR during generation: {str(e)}")
        import traceback
        traceback.print_exc()
        gen_request.status = 'failed'
        db.session.commit()
        return None

def test_professor_workload():
    """Display professor workload analysis"""
    print_section("👨‍🏫 PROFESSOR WORKLOAD ANALYSIS")
    
    professors = Professor.query.all()
    
    for prof in professors:
        assignments = ProfessorModuleElement.query.filter_by(professor_id=prof.id).all()
        
        # Calculate total hours
        total_hours = 0
        cours_count = td_count = tp_count = 0
        
        for assign in assignments:
            me = assign.module_element
            if assign.type == 'cours':
                total_hours += (me.cours_hours or 0)
                cours_count += 1
            elif assign.type == 'td':
                total_hours += (me.td_hours or 0)
                td_count += 1
            elif assign.type == 'tp':
                total_hours += (me.tp_hours or 0)
                tp_count += 1
        
        max_hours = prof.professor_type.max_hours
        utilization = (total_hours / max_hours * 100) if max_hours > 0 else 0
        
        print(f"\n{prof.user.name}")
        print(f"  Type: {prof.professor_type.name}")
        print(f"  Max hours: {max_hours}h")
        print(f"  Assigned hours: {total_hours}h")
        print(f"  Utilization: {utilization:.1f}%")
        print(f"  Breakdown: {cours_count} cours, {td_count} td, {tp_count} tp")
        
        if utilization > 100:
            print(f"  ⚠️  WARNING: Overloaded by {total_hours - max_hours}h!")
        elif utilization < 50:
            print(f"  ℹ️  INFO: Underutilized ({max_hours - total_hours}h available)")

def main():
    """Main test function"""
    app = create_app('development')
    
    with app.app_context():
        print("\n" + "="*70)
        print("  🎓 COMPUTER SCIENCE MAJOR - COMPLETE TIMETABLE TEST")
        print("="*70)
        print(f"\n  Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Step 1: Verify data
        if not verify_data():
            print("\n❌ Data verification failed! Please run the seeding script first.")
            return
        
        # Step 2: Test professor workload
        test_professor_workload()
        
        # Step 3: Generate timetable
        result = test_global_timetable_generation()
        
        if result and result.get('success'):
            print("\n" + "="*70)
            print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
            print("="*70)
            print("\n📋 Next Steps:")
            print("   1. Review the generated schedule in the database")
            print("   2. Check for any conflicts or warnings")
            print("   3. Use the API to retrieve and display the timetable")
            print("   4. Test modifications and regeneration")
        else:
            print("\n" + "="*70)
            print("⚠️  TESTS COMPLETED WITH ISSUES")
            print("="*70)
            print("\n   Please review the errors and warnings above")

if __name__ == '__main__':
    main()
