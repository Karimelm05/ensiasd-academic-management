"""
Computer Science Major Test Data Seeder
Creates CS major with realistic modules for global timetable testing
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import (
    AcademicSession, Major, Module, ModuleElement,
    Professor, User, ProfessorType, ProfessorModuleElement,
    Classroom, ScheduleConflict, Schedule, TimetableGenerationRequest,
    ProfessorAvailability
)
from datetime import date, time, datetime, timedelta
import json

def clean_database():
    """Clean all relevant tables using raw SQL"""
    print("\n🗑️  Cleaning database...")
    
    db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 0"))
    
    tables = [
        'schedule_conflicts', 'schedules', 'timetable_generation_requests',
        'timetable_generation_detail_logs', 'professor_availabilities',
        'professor_module_elements', 'enrollments', 'event_schedules',
        'module_elements', 'modules', 'professors', 'professor_types',
        'classrooms', 'majors', 'academic_sessions'
    ]
    
    for table in tables:
        try:
            db.session.execute(db.text(f"TRUNCATE TABLE {table}"))
        except Exception as e:
            pass
    
    db.session.execute(db.text("DELETE FROM users WHERE type = 'professor'"))
    db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 1"))
    db.session.commit()
    print("✓ Database cleaned")

def seed_academic_session():
    """Create academic session"""
    print("\n📅 Creating academic session...")
    session = AcademicSession(
        name='Fall Semester 2025 - Computer Science',
        academic_year='2025-2026',
        start_date=date(2025, 9, 1),
        end_date=date(2025, 12, 20),
        is_active=True
    )
    db.session.add(session)
    db.session.flush()
    print(f"✓ Created: {session.name}")
    return session

def seed_major():
    """Create Computer Science major"""
    print("\n🎓 Creating Computer Science major...")
    major = Major(
        name='Computer Science',
        description='Bachelor of Science in Computer Science',
        academic_year='2025-2026',
        semester=7
    )
    db.session.add(major)
    db.session.flush()
    print(f"✓ Created: {major.name}")
    return major

def seed_classrooms():
    """Create adequate classrooms"""
    print("\n🏫 Creating classrooms...")
    classrooms = []
    
    classroom_data = [
        ('Amphi A', 120),
        ('Amphi B', 150),
        ('Lab 101', 30),
        ('Lab 102', 30),
        ('Lab 103', 30),
        ('Room 201', 40),
        ('Room 202', 40),
        ('Room 203', 40),
        ('Room 301', 35),
        ('Room 302', 35),
        ('Room 303', 35),
        ('Room 304', 35),
        ('Seminar A', 25),
        ('Seminar B', 25),
        ('Lab 201', 28),
    ]
    
    for name, capacity in classroom_data:
        room = Classroom(
            name=name,
            capacity=capacity,
            building='Main Campus'
        )
        db.session.add(room)
        classrooms.append(room)
    
    db.session.flush()
    print(f"✓ Created {len(classrooms)} classrooms")
    return classrooms

def seed_professors():
    """Create CS professors"""
    print("\n👨‍🏫 Creating professors...")
    
    prof_type = ProfessorType(
        name='Full-Time',
        max_hours=40,
        cours_hours_weight=1.0,
        td_hours_weight=1.5,
        tp_hours_weight=1.0
    )
    db.session.add(prof_type)
    db.session.flush()
    
    # CS professors with realistic names
    prof_names = [
        'Dr. Smith',      # Data Structures
        'Dr. Johnson',    # Programming
        'Dr. Williams',   # Databases
        'Dr. Brown',      # AI/ML
        'Dr. Davis',      # Web Dev
        'Dr. Miller',     # Networks
    ]
    
    professors = []
    for name in prof_names:
        user = User(
            name=name,
            email=f'{name.lower().replace(" ", "").replace(".", "")}@cs.edu',
            password='hashed_password',
            type='professor'
        )
        db.session.add(user)
        db.session.flush()
        
        prof = Professor(
            user_id=user.id,
            professor_type_id=prof_type.id,
            grade='Professor'
        )
        db.session.add(prof)
        db.session.flush()
        professors.append(prof)
    
    print(f"✓ Created {len(professors)} professors")
    return professors

def seed_cs_modules(major, professors):
    """Create CS modules with realistic structure"""
    print("\n📚 Creating Computer Science modules...")
    
    # Realistic CS curriculum with multiple modules including TP
    modules_config = [
        ('CS201', 'Data Structures & Algorithms', 2, 2, 2, 0, 0, 0),  # Dr. Smith
        ('CS101', 'Introduction to Programming', 2, 2, 2, 1, 1, 1),   # Dr. Johnson
        ('CS301', 'Database Systems', 2, 2, 2, 2, 2, 2),              # Dr. Williams
        ('CS401', 'Web Development', 2, 2, 0, 4, 4, None),            # Dr. Davis - no TP
    ]
    
    modules = []
    for module_config in modules_config:
        code, name, cours_h, td_h, tp_h, prof_c, prof_t, prof_p = module_config
        
        # Create module
        module = Module(
            code=code,
            name=name,
            major_id=major.id,
            credits=6,
            description=f'{name} - Core CS Module'
        )
        db.session.add(module)
        db.session.flush()
        
        # Create module element
        module_elem = ModuleElement(
            module_id=module.id,
            cours_hours=cours_h,
            td_hours=td_h,
            tp_hours=tp_h
        )
        db.session.add(module_elem)
        db.session.flush()
        
        # Create professor assignments
        if cours_h > 0 and prof_c is not None:
            assignment = ProfessorModuleElement(
                professor_id=professors[prof_c].id,
                module_element_id=module_elem.id,
                type='cours'
            )
            db.session.add(assignment)
        
        if td_h > 0 and prof_t is not None:
            assignment = ProfessorModuleElement(
                professor_id=professors[prof_t].id,
                module_element_id=module_elem.id,
                type='td'
            )
            db.session.add(assignment)
        
        if tp_h > 0 and prof_p is not None:
            assignment = ProfessorModuleElement(
                professor_id=professors[prof_p].id,
                module_element_id=module_elem.id,
                type='tp'
            )
            db.session.add(assignment)
        
        modules.append(module)
        print(f"✓ {code}: {name}")
        print(f"   Cours: {cours_h}h, TD: {td_h}h, TP: {tp_h}h")
    
    db.session.flush()
    return modules

def calculate_requirements(modules):
    """Calculate total scheduling requirements"""
    print("\n📊 Calculating requirements...")
    
    total_cours = 0
    total_td = 0
    total_tp_groups = 0
    
    for module in modules:
        if module.module_elements:
            elem = module.module_elements[0]
            if elem.cours_hours > 0:
                total_cours += 1
            if elem.td_hours > 0:
                total_td += 1
            if elem.tp_hours > 0:
                total_tp_groups += 2  # 2 groups per TP
    
    total_requirements = total_cours + total_td + total_tp_groups
    
    print(f"   Cours sessions: {total_cours}")
    print(f"   TD sessions: {total_td}")
    print(f"   TP groups: {total_tp_groups}")
    print(f"   Total requirements: {total_requirements}")
    
    slots_per_week = 6 * 4  # 6 days × 4 periods
    print(f"\n   Available slots per week: {slots_per_week}")
    print(f"   Requirements: {total_requirements}")
    
    if total_requirements > slots_per_week:
        print(f"   ⚠️  WARNING: Requirements ({total_requirements}) exceed slots ({slots_per_week})")
    else:
        print(f"   ✅ Requirements fit within available slots")
    
    return total_requirements

def main():
    """Main seeding function"""
    app = create_app('development')
    
    with app.app_context():
        print("\n" + "="*80)
        print("COMPUTER SCIENCE MAJOR TEST DATA SEEDER")
        print("="*80)
        
        clean_database()
        
        session = seed_academic_session()
        major = seed_major()
        classrooms = seed_classrooms()
        professors = seed_professors()
        modules = seed_cs_modules(major, professors)
        
        total_reqs = calculate_requirements(modules)
        
        db.session.commit()
        
        print("\n" + "="*80)
        print("✅ SEEDING COMPLETE!")
        print("="*80)
        print(f"\n📊 Summary:")
        print(f"   Academic Sessions: 1")
        print(f"   Majors: 1 (Computer Science)")
        print(f"   Modules: {len(modules)}")
        print(f"   Professors: {len(professors)}")
        print(f"   Classrooms: {len(classrooms)}")
        print(f"   Total Requirements: {total_reqs}")
        print(f"\n✅ Ready for Computer Science timetable generation!")
        print("="*80 + "\n")

if __name__ == '__main__':
    main()
