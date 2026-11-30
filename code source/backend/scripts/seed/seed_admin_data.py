"""
Sample Data Seeder for Admin Phase 1

This script creates sample data to test the admin functionality.
Run this after migrations are applied.

Usage:
    python seed_admin_data.py
"""

import sys
from pathlib import Path

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import (
    User, Admin, Professor, Student, AcademicSession,
    Major, Classroom, Module, Element, ModuleElement,
    ProfessorType
)
from werkzeug.security import generate_password_hash
from datetime import datetime, date


def seed_data():
    app = create_app('development')
    
    with app.app_context():
        print("Starting data seeding...")
        
        # Clear existing data (optional - comment out if you want to keep existing data)
        # db.drop_all()
        # db.create_all()
        
        # 1. Create Admin User (idempotent)
        print("\n1. Creating Admin User...")
        admin_user = User.query.filter_by(email="admin@university.edu").first()
        if admin_user:
            print(f"   ✓ Admin user already exists: {admin_user.email} (ID: {admin_user.id})")
            admin = Admin.query.filter_by(user_id=admin_user.id).first()
            if not admin:
                admin = Admin(user_id=admin_user.id, department="IT & Academic Affairs", permissions="full_access")
                db.session.add(admin)
                db.session.commit()
                print(f"   ✓ Admin record created for existing user (ID: {admin.id})")
        else:
            admin_user = User(
                name="System Administrator",
                email="admin@university.edu",
                password=generate_password_hash("admin123"),
                type="admin"
            )
            db.session.add(admin_user)
            db.session.commit()

            admin = Admin(
                user_id=admin_user.id,
                department="IT & Academic Affairs",
                permissions="full_access"
            )
            db.session.add(admin)
            db.session.commit()
            print(f"   ✓ Admin created: {admin_user.email} (ID: {admin.id})")

        # Ensure test-friendly admin exists (OpenAPI example uses username='admin' password='secret')
        test_admin = User.query.filter((User.name == 'admin') | (User.email == 'admin')).first()
        if not test_admin:
            test_admin = User(
                name='admin',
                email='admin',
                password=generate_password_hash('secret'),
                type='admin'
            )
            db.session.add(test_admin)
            db.session.commit()
            test_admin_record = Admin.query.filter_by(user_id=test_admin.id).first()
            if not test_admin_record:
                test_admin_record = Admin(user_id=test_admin.id, department='Test', permissions='full_access')
                db.session.add(test_admin_record)
                db.session.commit()
            print("   ✓ Test admin created: admin / secret")
        else:
            print("   ○ Test admin already exists")
        
        # 2. Create Professor Types (idempotent)
        print("\n2. Creating Professor Types...")
        prof_types = [
            ("Full-Time", 40, "5000"),
            ("Part-Time", 20, "3000"),
            ("Adjunct", 15, "2500"),
        ]
        created_count = 0
        for name, maxh, cost in prof_types:
            existing_pt = ProfessorType.query.filter_by(name=name).first()
            if existing_pt:
                continue
            pt = ProfessorType(name=name, max_hours=maxh, hourly_cost=cost)
            db.session.add(pt)
            created_count += 1
        if created_count:
            db.session.commit()
        print(f"   ✓ Created {created_count} new professor types")
        
        # 3. Create Sample Professors (create 10+ for testing)
        print("\n3. Creating Sample Professors...")
        professors = []
        prof_data = [
            ("Dr. John Smith", "john.smith@university.edu", "Computer Science", 1),
            ("Dr. Jane Doe", "jane.doe@university.edu", "Mathematics", 1),
            ("Prof. Alice Johnson", "alice.johnson@university.edu", "Physics", 2),
            ("Prof. Bob Wilson", "bob.wilson@university.edu", "Engineering", 1),
            ("Dr. Carol Martinez", "carol.martinez@university.edu", "Chemistry", 2),
            ("Prof. David Lee", "david.lee@university.edu", "Biology", 1),
            ("Dr. Emma Brown", "emma.brown@university.edu", "Literature", 3),
            ("Prof. Frank Miller", "frank.miller@university.edu", "History", 2),
            ("Dr. Grace Davis", "grace.davis@university.edu", "Economics", 1),
            ("Prof. Henry Taylor", "henry.taylor@university.edu", "Philosophy", 3),
            ("Dr. Iris Anderson", "iris.anderson@university.edu", "Psychology", 1),
        ]
        
        for idx, (name, email, grade, type_id) in enumerate(prof_data):
            user = User.query.filter_by(email=email).first()
            prof = None
            
            if user:
                prof = Professor.query.filter_by(user_id=user.id).first()
                if prof:
                    professors.append(prof)
                    continue
            else:
                user = User(
                    name=name,
                    email=email,
                    password=generate_password_hash("prof123"),
                    type="professor"
                )
                db.session.add(user)
                db.session.commit()

            prof = Professor(
                user_id=user.id,
                grade=grade,
                professor_type_id=type_id,
                office=f"Office {idx + 1}"
            )
            db.session.add(prof)
            db.session.commit()
            professors.append(prof)
            print(f"   ✓ Professor created: {name} (ID: {prof.id})")
        
        # 4. Create Academic Sessions (10+ for testing)
        print("\n4. Creating Academic Sessions...")
        sessions = []
        session_data = [
            ("Autumn 2025", "2025-2026", date(2025, 9, 1), date(2026, 1, 31), True),
            ("Spring 2026", "2025-2026", date(2026, 2, 1), date(2026, 6, 30), False),
            ("Summer 2026", "2026-2027", date(2026, 7, 1), date(2026, 8, 31), False),
            ("Autumn 2026", "2026-2027", date(2026, 9, 1), date(2027, 1, 31), False),
            ("Spring 2027", "2026-2027", date(2027, 2, 1), date(2027, 6, 30), False),
        ]
        for name, year, start, end, is_active in session_data:
            existing_sess = AcademicSession.query.filter_by(name=name).first()
            if existing_sess:
                sessions.append(existing_sess)
                continue
            session = AcademicSession(
                name=name,
                academic_year=year,
                start_date=start,
                end_date=end,
                is_active=is_active,
                created_by_admin_id=admin.id
            )
            db.session.add(session)
            db.session.commit()
            sessions.append(session)
            print(f"   ✓ Academic Session created: {name}")
        
        # 5. Create Majors (10+ for testing)
        print("\n5. Creating Majors...")
        majors = []
        major_data = [
            "Computer Science", "Mathematics", "Physics", "Engineering",
            "Chemistry", "Biology", "Literature", "History",
            "Economics", "Psychology", "Sociology", "Business Administration"
        ]
        for idx, major_name in enumerate(major_data):
            existing_major = Major.query.filter_by(name=major_name).first()
            if existing_major:
                majors.append(existing_major)
                print(f"   ○ Major already exists: {major_name}")
                continue
            major = Major(
                name=major_name,
                description=f"4-year program in {major_name}",
                academic_year="2025-2026",
                semester=1,
                responsible_professor_id=professors[idx % len(professors)].id,
                created_by_admin_id=admin.id
            )
            db.session.add(major)
            db.session.commit()
            majors.append(major)
            print(f"   ✓ Major created: {major_name}")
        
        # 6. Create Classrooms (10+ for testing)
        print("\n6. Creating Classrooms...")
        classrooms = []
        classroom_data = [
            ("Amphi A", 150, "Building A", "Projector, Microphone, Sound System"),
            ("Lab 101", 30, "Engineering Wing", "Computers, Projector"),
            ("Room 205", 40, "Building B", "Whiteboard, Projector"),
            ("Amphi B", 200, "Building A", "Projector, Microphone, Sound System"),
            ("Lab 102", 25, "Engineering Wing", "Computers, Lab Equipment"),
            ("Room 301", 50, "Building C", "Interactive Board, Cameras"),
            ("Seminar A", 20, "Building D", "Discussion Tables"),
            ("Lab 103", 35, "Engineering Wing", "Lab Equipment"),
            ("Room 401", 60, "Building A", "Projector, Whiteboard"),
            ("Amphi C", 250, "Building E", "Full AV System"),
            ("Lab 104", 28, "Engineering Wing", "Testing Equipment"),
        ]
        for idx, (name, capacity, building, equipment) in enumerate(classroom_data):
            existing_classroom = Classroom.query.filter_by(name=name).first()
            if existing_classroom:
                classrooms.append(existing_classroom)
                print(f"   ○ Classroom already exists: {name}")
                continue
            classroom = Classroom(
                name=name,
                capacity=capacity,
                building=building,
                equipment=equipment,
                created_by_admin_id=admin.id
            )
            db.session.add(classroom)
            db.session.commit()
            classrooms.append(classroom)
            print(f"   ✓ Classroom created: {name}")
        
        # 7. Create Modules (10+ for testing)
        print("\n7. Creating Modules...")
        modules = []
        module_data = [
            ("CS201", "Data Structures", "Study of algorithms and data structures", 6, majors[0].id),
            ("CS101", "Introduction to Programming", "Basic programming concepts", 6, majors[0].id),
            ("CS301", "Database Systems", "Design and implementation of databases", 6, majors[0].id),
            ("CS401", "Artificial Intelligence", "Machine learning and AI concepts", 6, majors[0].id),
            ("MATH201", "Linear Algebra", "Vector spaces and matrices", 6, majors[1].id),
            ("MATH301", "Calculus II", "Advanced calculus topics", 6, majors[1].id),
            ("PHY101", "Classical Mechanics", "Newton's laws and dynamics", 6, majors[2].id),
            ("PHY201", "Electromagnetism", "Electric and magnetic fields", 6, majors[2].id),
            ("ENG201", "Circuit Analysis", "Basic circuit theory", 6, majors[3].id),
            ("CHEM101", "General Chemistry", "Introduction to chemistry", 6, majors[4].id),
        ]
        for code, name, desc, credits, major_id in module_data:
            existing_module = Module.query.filter_by(code=code).first()
            if existing_module:
                modules.append(existing_module)
                print(f"   ○ Module already exists: {code}")
                continue
            module = Module(
                code=code,
                name=name,
                description=desc,
                credits=credits,
                major_id=major_id,
                created_by_admin_id=admin.id
            )
            db.session.add(module)
            db.session.commit()
            modules.append(module)
            print(f"   ✓ Module created: {code} - {name}")
        
        # 8. Create Elements (10+ for testing)
        print("\n8. Creating Elements...")
        elements = []
        element_data = [
            ("CS201-COURS", "Data Structures Theory", "Theoretical concepts of data structures"),
            ("CS201-TD", "Data Structures TD", "Directed work for data structures"),
            ("CS201-TP", "Data Structures TP", "Practical work for data structures"),
            ("CS101-COURS", "Programming Theory", "Theoretical concepts of programming"),
            ("CS101-TP", "Programming Practical", "Hands-on programming"),
            ("MATH201-COURS", "Linear Algebra Theory", "Theoretical concepts of linear algebra"),
            ("MATH201-TD", "Linear Algebra TD", "Linear algebra exercises"),
            ("PHY101-COURS", "Mechanics Theory", "Theoretical mechanics"),
            ("PHY101-TP", "Mechanics Lab", "Physics laboratory"),
            ("ENG201-COURS", "Circuit Theory", "Circuit analysis theory"),
            ("ENG201-TP", "Circuit Lab", "Practical circuit design"),
        ]
        for code, name, desc in element_data:
            existing_element = Element.query.filter_by(code=code).first()
            if existing_element:
                elements.append(existing_element)
                print(f"   ○ Element already exists: {code}")
                continue
            element = Element(
                code=code,
                name=name,
                description=desc
            )
            db.session.add(element)
            db.session.commit()
            elements.append(element)
            print(f"   ✓ Element created: {code}")
        
        # 9. Create Module-Element Associations
        print("\n9. Creating Module-Element Associations...")
        me_data = [
            (modules[0].id, elements[0].id, 30, 20, 20, 4, "morning"),
            (modules[0].id, elements[1].id, 0, 20, 0, 3, "afternoon"),
            (modules[0].id, elements[2].id, 0, 0, 20, 3, "afternoon"),
            (modules[1].id, elements[3].id, 30, 15, 15, 5, "morning"),
            (modules[1].id, elements[4].id, 0, 0, 15, 4, "afternoon"),
            (modules[2].id, elements[5].id, 25, 20, 15, 4, "morning"),
            (modules[3].id, elements[6].id, 30, 15, 15, 5, "morning"),
            (modules[4].id, elements[7].id, 25, 20, 20, 4, "afternoon"),
            (modules[5].id, elements[8].id, 0, 0, 20, 3, "afternoon"),
            (modules[6].id, elements[9].id, 30, 15, 15, 5, "morning"),
        ]
        created_me = 0
        for mod_id, elem_id, cours, td, tp, priority, time_slot in me_data:
            existing_me = ModuleElement.query.filter_by(module_id=mod_id, element_id=elem_id).first()
            if existing_me:
                print(f"   ○ Association already exists")
                continue
            me = ModuleElement(
                module_id=mod_id,
                element_id=elem_id,
                cours_hours=cours,
                td_hours=td,
                tp_hours=tp,
                priority_level=priority,
                preferred_time_slot=time_slot
            )
            db.session.add(me)
            db.session.commit()
            created_me += 1
        print(f"   ✓ Created {created_me} module-element associations")
        
        # 10. Create Sample Students (10+ for testing)
        print("\n10. Creating Sample Students...")
        student_data = [
            ("Alice Johnson", "alice.johnson@student.edu", "STU2025001", majors[0].id),
            ("Bob Smith", "bob.smith@student.edu", "STU2025002", majors[0].id),
            ("Carol Davis", "carol.davis@student.edu", "STU2025003", majors[0].id),
            ("David Wilson", "david.wilson@student.edu", "STU2025004", majors[1].id),
            ("Emma Brown", "emma.brown@student.edu", "STU2025005", majors[1].id),
            ("Frank Martinez", "frank.martinez@student.edu", "STU2025006", majors[2].id),
            ("Grace Lee", "grace.lee@student.edu", "STU2025007", majors[2].id),
            ("Henry Taylor", "henry.taylor@student.edu", "STU2025008", majors[3].id),
            ("Iris Anderson", "iris.anderson@student.edu", "STU2025009", majors[4].id),
            ("Jack Thompson", "jack.thompson@student.edu", "STU2025010", majors[0].id),
            ("Karen White", "karen.white@student.edu", "STU2025011", majors[1].id),
        ]
        created_students = 0
        for name, email, student_num, major_id in student_data:
            user = User.query.filter_by(email=email).first()
            if user:
                student = Student.query.filter_by(user_id=user.id).first()
                if student:
                    print(f"   ○ Student already exists: {name}")
                    continue
            else:
                user = User(
                    name=name,
                    email=email,
                    password=generate_password_hash("student123"),
                    type="student"
                )
                db.session.add(user)
                db.session.commit()

            student = Student(
                user_id=user.id,
                student_number=student_num,
                major_id=major_id
            )
            db.session.add(student)
            db.session.commit()
            created_students += 1
        print(f"   ✓ Created {created_students} students")
        
        print("\n" + "="*60)
        print("✓ Data seeding completed successfully!")
        print("="*60)
        print("\nLogin Credentials:")
        print(f"  Admin: admin@university.edu / admin123")
        print(f"  Professor: john.smith@university.edu / prof123")
        print(f"  Student: alice.johnson@student.edu / student123")
        print("="*60)


if __name__ == '__main__':
    seed_data()
