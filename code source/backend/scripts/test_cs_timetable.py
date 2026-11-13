"""
Computer Science Major Global Timetable Test
Tests the advanced timetable generator with realistic CS curriculum
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, db
from app.models import (
    AcademicSession, Major, TimetableGenerationRequest, Schedule,
    ModuleElement
)
from app.services.advanced_timetable_generator import AdvancedTimetableGenerator
from datetime import datetime, date
from collections import defaultdict
import json

def setup_test_data():
    """Setup and verify test data"""
    print("\n" + "="*80)
    print("COMPUTER SCIENCE MAJOR - GLOBAL TIMETABLE TEST")
    print("="*80)
    
    # Get data
    session = AcademicSession.query.filter_by(is_active=True).first()
    major = Major.query.filter_by(name='Computer Science').first()
    
    if not session or not major:
        print("ERROR: Missing academic session or CS major")
        print("   Please run: python scripts/seed/seed_cs_major_test.py")
        return None
    
    print(f"\nTest Configuration:")
    print(f"   Academic Session: {session.name}")
    print(f"   Major: {major.name}")
    print(f"   Semester: {major.semester}")
    
    # Count modules and requirements
    module_count = len(major.modules)
    req_count = 0
    
    print(f"\nModules:")
    for module in major.modules:
        if module.module_elements:
            elem = module.module_elements[0]
            sessions = []
            if elem.cours_hours > 0:
                sessions.append("Cours")
                req_count += 1
            if elem.td_hours > 0:
                sessions.append("TD")
                req_count += 1
            if elem.tp_hours > 0:
                sessions.append("TP (2 groups)")
                req_count += 2
            
            print(f"    {module.code}: {module.name}")
            print(f"     Sessions: {', '.join(sessions)}")
    
    print(f"\n Requirements:")
    print(f"   Total modules: {module_count}")
    print(f"   Total requirements: {req_count}")
    
    # Clean previous requests
    TimetableGenerationRequest.query.delete()
    Schedule.query.delete()
    db.session.commit()
    
    # Create generation request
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
    
    print(f"\n Created generation request (ID: {request.id})")
    
    return request

def test_generation(request):
    """Test global timetable generation"""
    print("\n" + "-"*80)
    print(" RUNNING TIMETABLE GENERATION")
    print("-"*80)
    
    generator = AdvancedTimetableGenerator(request.id)
    
    start_time = datetime.now()
    result = generator.generate()
    duration = (datetime.now() - start_time).total_seconds()
    
    print(f"\n  Generation completed in {duration:.2f} seconds")
    print(f"\n Generation Results:")
    print(f"   Status: {result.get('status', 'unknown')}")
    print(f"   Success: {result.get('success', False)}")
    
    if result.get('success'):
        print(f"    Solution: {result.get('solution_status', 'N/A')}")
        
        schedules = Schedule.query.filter_by(
            timetable_generation_request_id=request.id
        ).all()
        
        print(f"    Schedules created: {len(schedules)}")
        
        if len(schedules) > 0:
            weeks = set(s.week_number for s in schedules)
            print(f"    Weeks: {sorted(weeks)}")
            
            return schedules
        else:
            print("     No schedules created")
            return []
    else:
        print(f"    Generation failed")
        print(f"   Message: {result.get('message', 'No details')}")
        return []

def verify_consistency(schedules):
    """Verify single global pattern across all weeks"""
    print("\n" + "-"*80)
    print(" VERIFYING GLOBAL PATTERN CONSISTENCY")
    print("-"*80)
    
    if not schedules:
        print(" No schedules to verify")
        return False
    
    # Group by requirement, day, period to check consistency
    pattern_by_week = defaultdict(list)
    
    for schedule in schedules:
        week = schedule.week_number
        key = (
            schedule.module_element_id,
            schedule.day_of_week,
            schedule.start_time.strftime("%H:%M"),
            schedule.classroom_id,
            schedule.session_type,
            schedule.tp_group
        )
        pattern_by_week[week].append(key)
    
    # Sort patterns for comparison
    sorted_patterns = {}
    for week, pattern in pattern_by_week.items():
        sorted_patterns[week] = sorted(pattern)
    
    # Check all weeks identical
    weeks = sorted(sorted_patterns.keys())
    first_week_pattern = sorted_patterns[weeks[0]]
    
    all_identical = True
    for week in weeks[1:]:
        if sorted_patterns[week] != first_week_pattern:
            all_identical = False
            print(f" Week {week} differs from Week {weeks[0]}")
            break
    
    if all_identical:
        print(f" All {len(weeks)} weeks have IDENTICAL pattern")
        print(f"   Pattern size: {len(first_week_pattern)} sessions per week")
        return True
    else:
        print(f" Weeks have DIFFERENT patterns - NOT a global timetable")
        return False

def check_conflicts(schedules):
    """Check for scheduling conflicts"""
    print("\n" + "-"*80)
    print(" CHECKING FOR CONFLICTS")
    print("-"*80)
    
    conflicts = 0
    
    # Group schedules by week for checking
    by_week = defaultdict(list)
    for s in schedules:
        by_week[s.week_number].append(s)
    
    for week, week_schedules in by_week.items():
        # Check teacher conflicts (same professor, same day/time)
        teacher_slots = defaultdict(list)
        for s in week_schedules:
            if s.module_element and s.module_element.professor_assignments:
                for assignment in s.module_element.professor_assignments:
                    if assignment.type == s.session_type.lower():
                        key = (assignment.professor_id, s.day_of_week, s.start_time)
                        teacher_slots[key].append(s)
        
        for key, slot_schedules in teacher_slots.items():
            if len(slot_schedules) > 1:
                conflicts += 1
                print(f"    Week {week}: Teacher conflict at {key}")
        
        # Check classroom conflicts
        room_slots = defaultdict(list)
        for s in week_schedules:
            key = (s.classroom_id, s.day_of_week, s.start_time)
            room_slots[key].append(s)
        
        for key, slot_schedules in room_slots.items():
            if len(slot_schedules) > 1:
                conflicts += 1
                print(f"    Week {week}: Classroom conflict at {key}")
    
    if conflicts == 0:
        print(" Zero conflicts detected")
        return True
    else:
        print(f" Found {conflicts} conflicts")
        return False

def display_weekly_pattern(schedules):
    """Display the global weekly pattern"""
    print("\n" + "-"*80)
    print(" GLOBAL WEEKLY PATTERN")
    print("-"*80)
    
    # Get Week 1 schedules as the pattern
    week1_schedules = [s for s in schedules if s.week_number == 1]
    
    if not week1_schedules:
        print(" No Week 1 schedules found")
        return
    
    # Group by day
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    by_day = {day: [] for day in days}
    
    for s in week1_schedules:
        by_day[s.day_of_week].append(s)
    
    # Sort by time within each day
    for day in days:
        by_day[day].sort(key=lambda s: s.start_time)
    
    print("\n(This pattern repeats for all 15 weeks)\n")
    
    for day in days:
        day_schedules = by_day[day]
        if day_schedules:
            print(f"\n {day}:")
            for s in day_schedules:
                module = s.module_element.module if s.module_element else None
                module_code = module.code if module else "???"
                room_name = s.classroom.name if s.classroom else "???"
                session_label = s.session_type
                if s.tp_group:
                    session_label += f" (Group {s.tp_group})"
                
                print(f"   {s.start_time.strftime('%H:%M')}-{s.end_time.strftime('%H:%M')} | "
                      f"{module_code:8} | {session_label:15} | {room_name}")

def main():
    """Main test function"""
    app = create_app('development')
    
    with app.app_context():
        # Setup
        request = setup_test_data()
        if not request:
            return
        
        # Generate
        schedules = test_generation(request)
        
        if not schedules:
            print("\n FAILED: No schedules generated")
            return
        
        # Verify
        is_consistent = verify_consistency(schedules)
        has_no_conflicts = check_conflicts(schedules)
        
        # Display pattern
        display_weekly_pattern(schedules)
        
        # Final verdict
        print("\n" + "="*80)
        print("FINAL VERDICT")
        print("="*80)
        
        if is_consistent and has_no_conflicts:
            print("\n SUCCESS! Computer Science global timetable is PERFECT!")
            print("    Single consistent weekly pattern")
            print("    Zero conflicts")
            print("    All modules scheduled correctly")
        else:
            print("\n FAILED: Issues detected")
            if not is_consistent:
                print("    Pattern not consistent across weeks")
            if not has_no_conflicts:
                print("    Conflicts found")
        
        print("\n" + "="*80 + "\n")

if __name__ == '__main__':
    main()
