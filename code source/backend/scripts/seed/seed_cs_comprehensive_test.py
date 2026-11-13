"""
Comprehensive Computer Science Major Test with Professors and Module Assignments
Creates CS major with 7 modules, professors with different types, and assigns them to teach.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import create_app, db
from app.models import (
    AcademicSession, Major, Module, ModuleElement, Element,
    Professor, User, ProfessorType, ProfessorModuleElement,
    Classroom, ProfessorAvailability, Admin
)
from werkzeug.security import generate_password_hash
from datetime import date, time, datetime, timedelta
import json

def clean_database():
    """Clean all relevant tables"""
    print("\n🗑️  Cleaning database...")
    
    db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 0"))
    
    tables = [
        'schedule_conflicts', 'schedules', 'timetable_generation_requests',
        'timetable_generation_detail_logs', 'professor_availabilities',
        'professor_module_elements', 'enrollments', 'event_schedules',
        'module_elements', 'modules', 'professors', 'classrooms',
        'majors', 'academic_sessions'
    ]
    
    for table in tables:
        try:
            db.session.execute(db.text(f"TRUNCATE TABLE {table}"))
        except Exception as e:
            print(f"  Warning: Could not truncate {table}: {str(e)}")
    
    # Clean professor users
    db.session.execute(db.text("DELETE FROM users WHERE type = 'professor'"))
    db.session.execute(db.text("SET FOREIGN_KEY_CHECKS = 1"))
    db.session.commit()
    print("✓ Database cleaned")

def seed_professor_types():
    """Create diverse professor types"""
    print("\n👨‍🏫 Creating professor types...")
    
    # Get or create admin
    admin = Admin.query.first()
    admin_id = admin.id if admin else None
    
    prof_types_data = [
        ("Professeur Permanent (20h)", 20, 1.0, 1.0, 1.5, 0.0, False, "Full-time permanent professor"),
        ("Professeur Permanent (8h)", 8, 1.0, 1.0, 1.5, 0.0, False, "Part-time permanent professor"),
        ("Maître de Conférences", 16, 1.0, 1.0, 1.5, 0.0, False, "Senior lecturer"),
        ("Professeur Agrégé", 22, 1.0, 1.0, 1.5, 0.0, False, "Tenured professor"),
        ("Chargé de Cours", 12, 1.0, 1.0, 1.5, 180.0, True, "Course lecturer (vacataire)"),
        ("Maître Assistant", 10, 1.0, 1.0, 1.5, 200.0, True, "Assistant professor (vacataire)"),
        ("Doctorant", 6, 0.8, 0.8, 1.2, 100.0, True, "PhD teaching assistant"),
    ]
    
    created = 0
    for name, max_h, tp_w, cours_w, td_w, cost, vacataire, desc in prof_types_data:
        existing = ProfessorType.query.filter_by(name=name).first()
        if existing:
            print(f"  ○ Already exists: {name}")
            continue
        
        prof_type = ProfessorType(
            name=name,
            max_hours=max_h,
            tp_hours_weight=tp_w,
            cours_hours_weight=cours_w,
            td_hours_weight=td_w,
            hourly_cost=cost,
            is_vacataire=vacataire,
            description=desc,
            created_by_admin_id=admin_id
        )
        db.session.add(prof_type)
        created += 1
    
    if created:
        db.session.commit()
        print(f"✓ Created {created} professor types")
    else:
        print("✓ All professor types already exist")

def seed_professors():
    """Create professors with different types"""
    print("\n👨‍🏫 Creating professors...")
    
    professors_data = [
        ("Dr. Alice Martin", "alice.martin@university.edu", "Professeur Agrégé", "A", "Office 401"),
        ("Dr. Bob Johnson", "bob.johnson@university.edu", "Professeur Permanent (20h)", "A", "Office 402"),
        ("Dr. Carol Smith", "carol.smith@university.edu", "Maître de Conférences", "B", "Office 403"),
        ("Dr. David Brown", "david.brown@university.edu", "Professeur Permanent (8h)", "B", "Office 404"),
        ("Dr. Emma Wilson", "emma.wilson@university.edu", "Chargé de Cours", "C", "Office 405"),
        ("Dr. Frank Davis", "frank.davis@university.edu", "Maître Assistant", "C", "Office 406"),
        ("Michael Chen", "michael.chen@university.edu", "Doctorant", "D", "Office 407"),
        ("Dr. Grace Lee", "grace.lee@university.edu", "Professeur Permanent (20h)", "A", "Office 408"),
        ("Dr. Henry Taylor", "henry.taylor@university.edu", "Maître de Conférences", "B", "Office 409"),
        ("Sarah Anderson", "sarah.anderson@university.edu", "Chargé de Cours", "C", "Office 410"),
    ]
    
    professors = []
    for name, email, type_name, grade, office in professors_data:
        # Check if user exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            print(f"  ○ Already exists: {name}")
            professors.append(existing_user.professor)
            continue
        
        # Get professor type
        prof_type = ProfessorType.query.filter_by(name=type_name).first()
        if not prof_type:
            print(f"  ⚠️  Warning: Professor type '{type_name}' not found for {name}")
            continue
        
        # Create user
        user = User(
            name=name,
            email=email,
            password=generate_password_hash("professor123"),
            type='professor'
        )
        db.session.add(user)
        db.session.flush()
        
        # Create professor
        professor = Professor(
            user_id=user.id,
            grade=grade,
            professor_type_id=prof_type.id,
            office=office,
            hiring_date=date(2020, 9, 1),
            total_hours_assigned=0.0
        )
        db.session.add(professor)
        professors.append(professor)
        print(f"  ✓ Created: {name} ({type_name})")
    
    db.session.commit()
    print(f"✓ Total professors: {len(professors)}")
    return professors

def seed_academic_session():
    """Create academic session"""
    print("\n📅 Creating academic session...")
    session = AcademicSession(
        name='Fall Semester 2025 - CS Test',
        academic_year='2025-2026',
        start_date=date(2025, 9, 1),
        end_date=date(2025, 12, 20),
        is_active=True
    )
    db.session.add(session)
    db.session.flush()
    print(f"✓ Created: {session.name}")
    return session

def seed_major_with_modules(professors):
    """Create CS major with 7 modules"""
    print("\n🎓 Creating Computer Science major with 7 modules...")
    
    # Create major
    major = Major(
        name='Computer Science - L3',
        description='Bachelor of Science in Computer Science - 3rd Year',
        academic_year='2025-2026',
        semester=5,
        responsible_professor_id=professors[0].id if professors else None
    )
    db.session.add(major)
    db.session.flush()
    print(f"✓ Created major: {major.name}")
    
    # Define 7 modules with their elements
    # Format: cours_hours, td_hours, tp_hours (weekly hours)
    # IMPORTANT: Some modules have NO TP (tp_hours=0) for varied structure
    modules_data = [
        {
            "code": "CS301",
            "name": "Algorithms and Data Structures",
            "credits": 6,
            "cours_hours": 2,
            "td_hours": 2,
            "tp_hours": 0,  # NO TP - theory focused
        },
        {
            "code": "CS302",
            "name": "Database Systems",
            "credits": 6,
            "cours_hours": 2,
            "td_hours": 1,
            "tp_hours": 2,  # Has TP for practical SQL work
        },
        {
            "code": "CS303",
            "name": "Operating Systems",
            "credits": 5,
            "cours_hours": 2,
            "td_hours": 2,
            "tp_hours": 0,  # NO TP - theory and exercises only
        },
        {
            "code": "CS304",
            "name": "Web Development",
            "credits": 5,
            "cours_hours": 1,
            "td_hours": 2,
            "tp_hours": 3,  # Has TP for web coding practice
        },
        {
            "code": "CS305",
            "name": "Computer Networks",
            "credits": 5,
            "cours_hours": 2,
            "td_hours": 1,
            "tp_hours": 2,  # Has TP for network simulations
        },
        {
            "code": "CS306",
            "name": "Software Engineering",
            "credits": 6,
            "cours_hours": 2,
            "td_hours": 2,
            "tp_hours": 0,  # NO TP - methodology and theory focused
        },
        {
            "code": "CS307",
            "name": "Artificial Intelligence Fundamentals",
            "credits": 5,
            "cours_hours": 2,
            "td_hours": 1,
            "tp_hours": 2,  # Has TP for ML implementation
        },
    ]
    
    modules = []
    for mod_data in modules_data:
        module = Module(
            code=mod_data["code"],
            name=mod_data["name"],
            description=f"Description for {mod_data['name']}",
            credits=mod_data["credits"],
            major_id=major.id
        )
        db.session.add(module)
        db.session.flush()
        
        print(f"  ✓ Created module: {module.code} - {module.name}")
        
        # Create module element (one per module with all hour types)
        module_element = ModuleElement(
            module_id=module.id,
            cours_hours=mod_data.get("cours_hours", 0),
            td_hours=mod_data.get("td_hours", 0),
            tp_hours=mod_data.get("tp_hours", 0),
            priority_level=3
        )
        db.session.add(module_element)
        print(f"    • Hours: {mod_data.get('cours_hours', 0)}h cours, {mod_data.get('td_hours', 0)}h td, {mod_data.get('tp_hours', 0)}h tp")
        
        modules.append(module)
    
    db.session.commit()
    print(f"✓ Created {len(modules)} modules with their elements")
    return major, modules

def assign_professors_to_modules(professors, modules):
    """
    Assign professors to teach module elements
    Strategy:
    - Some modules: same teacher for Cours, TD, TP (full module ownership)
    - Some modules: different teachers for each type (distributed)
    - Some modules: Cours teacher also does TD, but different teacher for TP
    """
    print("\n📋 Assigning professors to modules...")
    
    if not professors:
        print("  ⚠️  No professors available for assignment")
        return
    
    assignments_count = 0
    prof_index = 0
    
    for idx, module in enumerate(modules):
        module_elements = ModuleElement.query.filter_by(module_id=module.id).all()
        
        print(f"\n  Module: {module.code} - {module.name}")
        
        for module_element in module_elements:
            # Determine session types needed
            types_to_assign = []
            if module_element.cours_hours and module_element.cours_hours > 0:
                types_to_assign.append('cours')
            if module_element.td_hours and module_element.td_hours > 0:
                types_to_assign.append('td')
            if module_element.tp_hours and module_element.tp_hours > 0:
                types_to_assign.append('tp')
            
            # Assignment strategy based on module index
            if idx % 3 == 0 and len(types_to_assign) >= 2:
                # Strategy 1: Same teacher for ALL types (full module)
                professor = professors[prof_index % len(professors)]
                prof_index += 1
                
                for session_type in types_to_assign:
                    existing = ProfessorModuleElement.query.filter_by(
                        professor_id=professor.id,
                        module_element_id=module_element.id,
                        type=session_type
                    ).first()
                    
                    if not existing:
                        assignment = ProfessorModuleElement(
                            professor_id=professor.id,
                            module_element_id=module_element.id,
                            type=session_type
                        )
                        db.session.add(assignment)
                        assignments_count += 1
                
                print(f"    ✓ ALL types → {professor.user.name} (Full module ownership)")
                
            elif idx % 3 == 1 and len(types_to_assign) == 3:
                # Strategy 2: Cours+TD same teacher, different for TP
                prof_cours_td = professors[prof_index % len(professors)]
                prof_index += 1
                prof_tp = professors[prof_index % len(professors)]
                prof_index += 1
                
                for session_type in ['cours', 'td']:
                    if session_type in types_to_assign:
                        existing = ProfessorModuleElement.query.filter_by(
                            professor_id=prof_cours_td.id,
                            module_element_id=module_element.id,
                            type=session_type
                        ).first()
                        
                        if not existing:
                            assignment = ProfessorModuleElement(
                                professor_id=prof_cours_td.id,
                                module_element_id=module_element.id,
                                type=session_type
                            )
                            db.session.add(assignment)
                            assignments_count += 1
                
                if 'tp' in types_to_assign:
                    existing = ProfessorModuleElement.query.filter_by(
                        professor_id=prof_tp.id,
                        module_element_id=module_element.id,
                        type='tp'
                    ).first()
                    
                    if not existing:
                        assignment = ProfessorModuleElement(
                            professor_id=prof_tp.id,
                            module_element_id=module_element.id,
                            type='tp'
                        )
                        db.session.add(assignment)
                        assignments_count += 1
                
                print(f"    ✓ COURS+TD → {prof_cours_td.user.name}")
                if 'tp' in types_to_assign:
                    print(f"    ✓ TP → {prof_tp.user.name}")
                
            else:
                # Strategy 3: Different teacher for each type
                for session_type in types_to_assign:
                    professor = professors[prof_index % len(professors)]
                    prof_index += 1
                    
                    existing = ProfessorModuleElement.query.filter_by(
                        professor_id=professor.id,
                        module_element_id=module_element.id,
                        type=session_type
                    ).first()
                    
                    if not existing:
                        assignment = ProfessorModuleElement(
                            professor_id=professor.id,
                            module_element_id=module_element.id,
                            type=session_type
                        )
                        db.session.add(assignment)
                        assignments_count += 1
                        
                        print(f"    ✓ {session_type.upper()} → {professor.user.name} ({professor.professor_type.name})")
    
    db.session.commit()
    print(f"\n✓ Created {assignments_count} professor assignments")

def add_professor_availabilities(professors):
    """Add some sample availabilities for professors"""
    print("\n📅 Adding professor availabilities...")
    
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    
    for professor in professors[:5]:  # Add for first 5 professors
        # Each professor available most days 8:00-18:00
        for day in days:
            availability = ProfessorAvailability(
                professor_id=professor.id,
                day_of_week=day,
                start_time=time(8, 0),
                end_time=time(18, 0),
                is_available=True,
                reason="Regular working hours"
            )
            db.session.add(availability)
        
        print(f"  ✓ Added availabilities for {professor.user.name}")
    
    db.session.commit()
    print("✓ Availabilities added")

def seed_classrooms():
    """Create adequate classrooms"""
    print("\n🏫 Creating classrooms...")
    classrooms = []
    
    classroom_data = [
        ('Amphi A', 150),
        ('Amphi B', 120),
        ('Lab 101', 30),
        ('Lab 102', 30),
        ('Lab 103', 30),
        ('Lab 104', 30),
        ('Room 201', 40),
        ('Room 202', 40),
        ('Room 203', 40),
        ('Room 204', 40),
        ('Room 301', 35),
        ('Room 302', 35),
        ('TD Room A', 45),
        ('TD Room B', 45),
        ('TD Room C', 40),
    ]
    
    for name, capacity in classroom_data:
        existing = Classroom.query.filter_by(name=name).first()
        if existing:
            classrooms.append(existing)
            continue
            
        room = Classroom(
            name=name,
            capacity=capacity,
            building="Main Building"
        )
        db.session.add(room)
        classrooms.append(room)
    
    db.session.commit()
    print(f"✓ Created {len(classroom_data)} classrooms")
    return classrooms

def print_summary():
    """Print summary of created data"""
    print("\n" + "="*60)
    print("📊 SEEDING SUMMARY")
    print("="*60)
    
    prof_types = ProfessorType.query.all()
    professors = Professor.query.all()
    majors = Major.query.all()
    modules = Module.query.all()
    module_elements = ModuleElement.query.all()
    assignments = ProfessorModuleElement.query.all()
    classrooms = Classroom.query.all()
    
    print(f"\n✓ Professor Types: {len(prof_types)}")
    for pt in prof_types:
        print(f"  • {pt.name} (Max: {pt.max_hours}h, Vacataire: {pt.is_vacataire})")
    
    print(f"\n✓ Professors: {len(professors)}")
    for prof in professors:
        assignments_count = len(prof.assignments)
        print(f"  • {prof.user.name} - {prof.professor_type.name} ({assignments_count} assignments)")
    
    print(f"\n✓ Majors: {len(majors)}")
    for major in majors:
        print(f"  • {major.name}")
    
    print(f"\n✓ Modules: {len(modules)}")
    for module in modules:
        elements = ModuleElement.query.filter_by(module_id=module.id).all()
        total_hours = sum((me.cours_hours or 0) + (me.td_hours or 0) + (me.tp_hours or 0) for me in elements)
        print(f"  • {module.code} - {module.name} ({total_hours}h total)")
    
    print(f"\n✓ Module Elements: {len(module_elements)}")
    print(f"✓ Professor Assignments: {len(assignments)}")
    print(f"✓ Classrooms: {len(classrooms)}")
    
    print("\n" + "="*60)
    print("✅ SEEDING COMPLETE - Ready for timetable generation!")
    print("="*60)

def main():
    """Main seeding function"""
    app = create_app('development')
    
    with app.app_context():
        print("\n" + "="*60)
        print("🚀 Starting Comprehensive CS Test Data Seeding")
        print("="*60)
        
        # Step 1: Clean database
        clean_database()
        
        # Step 2: Create professor types
        seed_professor_types()
        
        # Step 3: Create professors
        professors = seed_professors()
        
        # Step 4: Create academic session
        session = seed_academic_session()
        
        # Step 5: Create classrooms
        classrooms = seed_classrooms()
        
        # Step 6: Create major with 7 modules
        major, modules = seed_major_with_modules(professors)
        
        # Step 7: Assign professors to modules
        assign_professors_to_modules(professors, modules)
        
        # Step 8: Add professor availabilities
        add_professor_availabilities(professors)
        
        # Step 9: Print summary
        print_summary()
        
        print("\n🎉 All seeding complete! You can now:")
        print("   1. View the data in the database")
        print("   2. Generate timetables using the API")
        print("   3. Test the advanced timetable generation")

if __name__ == '__main__':
    main()
