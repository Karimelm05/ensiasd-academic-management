"""
Focused Test Data Seeder for Global Timetable Generation
Creates minimal but realistic data that CAN be scheduled with strict constraints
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
    """Clean all relevant tables using raw SQL to avoid FK constraints"""
    print("\n🗑️  Cleaning database...")
    
    # Disable foreign key checks temporarily
    db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 0"))
    
    # Truncate tables in any order
    tables = [
        'schedule_conflicts',
        'schedules',
        'timetable_generation_requests',
        'timetable_generation_detail_logs',
        'professor_availabilities',
        'professor_module_elements',
        'enrollments',
        'event_schedules',
        'module_elements',
        'modules',
        'professors',
        'professor_types',
        'classrooms',
        'majors',
        'academic_sessions'
    ]
    
    for table in tables:
        try:
            db.session.execute(db.text(f"TRUNCATE TABLE {table}"))
        except Exception as e:
            print(f"   Warning: Could not truncate {table}: {str(e)[:50]}")
    
    # Delete professor users
    db.session.execute(db.text("DELETE FROM users WHERE type = 'professor'"))
    
    # Re-enable foreign key checks
    db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 1"))
    
    db.session.commit()
    print("✓ Database cleaned")

def seed_academic_session():
    """Create academic session"""
    print("\n📅 Creating academic session...")
    session = AcademicSession(
        name='Test Semester - Autumn 2025',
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
    """Create single major"""
    print("\n🎓 Creating major...")
    major = Major(
        name='Ingénierie Logicielle',
        description='Software Engineering - Test Data',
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
    
    # Create 20 classrooms to ensure enough space
    for i in range(1, 21):
        room = Classroom(
            name=f'Salle {i}',
            capacity=35,
            building='Main Building'
        )
        db.session.add(room)
        classrooms.append(room)
    
    db.session.flush()
    print(f"✓ Created {len(classrooms)} classrooms")
    return classrooms

def seed_professors():
    """Create professors matching the image"""
    print("\n👨‍🏫 Creating professors...")
    
    # Create professor type
    prof_type = ProfessorType(
        name='Full-Time',
        max_hours=40,
        cours_hours_weight=1.0,
        td_hours_weight=1.5,
        tp_hours_weight=1.0
    )
    db.session.add(prof_type)
    db.session.flush()
    
    # Professors from the timetable image
    prof_names = [
        'OUASSAM',
        'KARBIL', 
        'SMIMITE',
        'SAAD',
        'AIT MAIT',
        'LAHSAINI',
        'EL BICHRI',
        'EL HADRI',
        'ELAASRI'
    ]
    
    professors = []
    for name in prof_names:
        user = User(
            name=f'Prof. {name}',
            email=f'{name.lower()}@ensias.ma',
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

def seed_modules(major, professors):
    """Create MINIMAL modules for testing - just 2 modules"""
    print("\n📚 Creating modules...")
    
    # Start with absolute minimum - 2 simple modules
    # Format: (code, name, cours_hours, td_hours, tp_hours, prof_idx_cours, prof_idx_td, prof_idx_tp)
    modules_config = [
        ('M231', 'Gestion de projet', 2, 2, 0, 0, 0, None),  # OUASSAM - Cours + TD only
        ('M236', 'Développement WEB', 2, 0, 0, 1, None, None),  # KARBIL - Cours only
    ]
    
    modules = []
    for module_config in modules_config:
        code, name, cours_h, td_h, tp_h, prof_c, prof_t, prof_p = module_config
        
        # Create module
        module = Module(
            code=code,
            name=name,
            major_id=major.id,
            credits=6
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
    
    # Calculate capacity
    slots_per_week = 5 * 4  # 5 days × 4 periods
    print(f"\n   Available slots per week: {slots_per_week}")
    print(f"   Requirements: {total_requirements}")
    
    if total_requirements > slots_per_week:
        print(f"   ⚠️  WARNING: Requirements ({total_requirements}) exceed slots ({slots_per_week})")
        print(f"   ⚠️  Some sessions will need to be scheduled in parallel")
    else:
        print(f"   ✅ Requirements fit within available slots")
    
    return total_requirements

def main():
    """Main seeding function"""
    app = create_app('development')
    
    with app.app_context():
        print("\n" + "="*80)
        print("FOCUSED TEST DATA SEEDER FOR GLOBAL TIMETABLE")
        print("="*80)
        
        # Clean database
        clean_database()
        
        # Seed data
        session = seed_academic_session()
        major = seed_major()
        classrooms = seed_classrooms()
        professors = seed_professors()
        modules = seed_modules(major, professors)
        
        # Calculate requirements
        total_reqs = calculate_requirements(modules)
        
        # Commit all
        db.session.commit()
        
        print("\n" + "="*80)
        print("✅ SEEDING COMPLETE!")
        print("="*80)
        print(f"\n📊 Summary:")
        print(f"   Academic Sessions: 1")
        print(f"   Majors: 1")
        print(f"   Modules: {len(modules)}")
        print(f"   Professors: {len(professors)}")
        print(f"   Classrooms: {len(classrooms)}")
        print(f"   Total Requirements: {total_reqs}")
        print(f"\n✅ Ready for global timetable generation!")
        print("="*80 + "\n")

if __name__ == '__main__':
    main()
