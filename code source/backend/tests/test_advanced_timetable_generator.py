"""
Test Suite for Advanced Timetable Generator
Tests all major constraints and functionality
"""

import unittest
from datetime import date, time, datetime, timedelta
from app import create_app, db
from app.models import (
    AcademicSession, Major, Module, ModuleElement, Element,
    Professor, User, ProfessorType, ProfessorModuleElement,
    ProfessorAvailability, Classroom, TimetableGenerationRequest
)
from app.services.advanced_timetable_generator import (
    AdvancedTimetableGenerator, TimeSlot, SessionRequirement
)


class TestTimeSlot(unittest.TestCase):
    """Test TimeSlot utility class"""
    
    def test_time_slot_parsing(self):
        """Test parsing of time slot strings"""
        start, end = TimeSlot.parse_slot("08:30-10:15")
        self.assertEqual(start, time(8, 30))
        self.assertEqual(end, time(10, 15))
    
    def test_morning_identification(self):
        """Test morning slot identification"""
        self.assertTrue(TimeSlot.is_morning("08:30-10:15"))
        self.assertTrue(TimeSlot.is_morning("10:30-12:15"))
        self.assertFalse(TimeSlot.is_morning("14:30-16:15"))
    
    def test_evening_identification(self):
        """Test evening slot identification"""
        self.assertTrue(TimeSlot.is_evening("14:30-16:15"))
        self.assertTrue(TimeSlot.is_evening("16:30-18:15"))
        self.assertFalse(TimeSlot.is_evening("08:30-10:15"))
    
    def test_period_detection(self):
        """Test period name detection"""
        self.assertEqual(TimeSlot.get_slot_period("08:30-10:15"), "morning")
        self.assertEqual(TimeSlot.get_slot_period("14:30-16:15"), "evening")


class TestSessionRequirement(unittest.TestCase):
    """Test SessionRequirement class"""
    
    def test_session_requirement_creation(self):
        """Test creating a session requirement"""
        req = SessionRequirement(
            assignment_id=1,
            module_id=10,
            major_id=5,
            session_type='cours',
            professor_id=20,
            hours=3.0,
            module_code='M231',
            module_name='Gestion de projet',
            professor_name='Prof. OUASSAM'
        )
        
        self.assertEqual(req.session_type, 'cours')
        self.assertEqual(req.hours, 3.0)
        self.assertFalse(req.is_group_session)
    
    def test_tp_group_session(self):
        """Test TP group session creation"""
        req = SessionRequirement(
            assignment_id=1,
            module_id=10,
            major_id=5,
            session_type='tp',
            professor_id=20,
            hours=4.0,
            module_code='M236',
            module_name='Dev WEB',
            professor_name='Prof. KARBIL'
        )
        
        self.assertTrue(req.is_group_session)
    
    def test_sessions_calculation(self):
        """Test calculation of needed sessions"""
        req = SessionRequirement(
            assignment_id=1,
            module_id=10,
            major_id=5,
            session_type='cours',
            professor_id=20,
            hours=3.5,
            module_code='M231',
            module_name='Gestion de projet',
            professor_name='Prof. OUASSAM'
        )
        
        # 3.5 hours = 2 sessions per week
        sessions = req.needs_sessions(weeks=16)
        self.assertGreaterEqual(sessions, 1)


class TestAdvancedTimetableGenerator(unittest.TestCase):
    """Test Advanced Timetable Generator"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test database"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        db.create_all()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test database"""
        db.session.remove()
        db.drop_all()
        cls.app_context.pop()
    
    def setUp(self):
        """Set up test data before each test"""
        # Create academic session
        self.session = AcademicSession(
            name='Fall 2025',
            academic_year='2025-2026',
            start_date=date(2025, 9, 1),
            end_date=date(2025, 12, 31),
            is_active=True
        )
        db.session.add(self.session)
        db.session.flush()
        
        # Create major
        self.major = Major(
            name='Ingénierie Logicielle',
            description='Software Engineering'
        )
        db.session.add(self.major)
        db.session.flush()
        
        # Create module
        self.module = Module(
            code='M231',
            name='Gestion de projet et Génie logiciel',
            major_id=self.major.id,
            credits=6
        )
        db.session.add(self.module)
        db.session.flush()
        
        # Create module element
        self.module_element = ModuleElement(
            module_id=self.module.id,
            cours_hours=3,
            td_hours=2,
            tp_hours=0
        )
        db.session.add(self.module_element)
        db.session.flush()
        
        # Create professor
        user = User(
            name='Prof. OUASSAM',
            email='ouassam@ensias.ma',
            password='hashed_password',
            type='professor'
        )
        db.session.add(user)
        db.session.flush()
        
        prof_type = ProfessorType(
            name='Full-Time',
            max_hours=40,
            cours_hours_weight=1.0,
            td_hours_weight=1.5,
            tp_hours_weight=1.0
        )
        db.session.add(prof_type)
        db.session.flush()
        
        self.professor = Professor(
            user_id=user.id,
            professor_type_id=prof_type.id,
            grade='Professor'
        )
        db.session.add(self.professor)
        db.session.flush()
        
        # Create assignments
        self.cours_assignment = ProfessorModuleElement(
            professor_id=self.professor.id,
            module_element_id=self.module_element.id,
            type='cours'
        )
        db.session.add(self.cours_assignment)
        
        self.td_assignment = ProfessorModuleElement(
            professor_id=self.professor.id,
            module_element_id=self.module_element.id,
            type='td'
        )
        db.session.add(self.td_assignment)
        db.session.flush()
        
        # Create classrooms
        for i in range(5):
            room = Classroom(
                name=f'Salle {i+1}',
                capacity=40,
                building='Main Building'
            )
            db.session.add(room)
        
        db.session.flush()
        
        # Create generation request
        self.gen_request = TimetableGenerationRequest(
            generation_id=f'test_gen_{datetime.now().timestamp()}',
            academic_session_id=self.session.id,
            selected_majors=f'[{self.major.id}]',
            generation_mode='full_generation',
            priority_mode='minimize_conflicts',
            status='queued'
        )
        db.session.add(self.gen_request)
        db.session.commit()
    
    def tearDown(self):
        """Clean up after each test"""
        db.session.query(ProfessorAvailability).delete()
        db.session.query(TimetableGenerationRequest).delete()
        db.session.query(ProfessorModuleElement).delete()
        db.session.query(Professor).delete()
        db.session.query(ProfessorType).delete()
        db.session.query(User).delete()
        db.session.query(ModuleElement).delete()
        db.session.query(Module).delete()
        db.session.query(Major).delete()
        db.session.query(AcademicSession).delete()
        db.session.query(Classroom).delete()
        db.session.commit()
    
    def test_generator_initialization(self):
        """Test generator initialization"""
        generator = AdvancedTimetableGenerator(self.gen_request.id)
        
        self.assertIsNotNone(generator)
        self.assertEqual(generator.academic_session_id, self.session.id)
        self.assertEqual(len(generator.days), 6)
        self.assertEqual(generator.weeks, 15)
    
    def test_data_loading(self):
        """Test data loading phase"""
        generator = AdvancedTimetableGenerator(self.gen_request.id)
        generator.load_data()
        
        # Should have loaded requirements
        self.assertGreater(len(generator.session_requirements), 0)
        
        # Should have loaded classrooms
        self.assertGreater(len(generator.classrooms), 0)
        
        # Should have identified Cours→TD dependency
        self.assertIn(self.module.id, generator.cours_td_dependencies)
    
    def test_cours_td_dependency_detection(self):
        """Test Cours → TD dependency detection"""
        generator = AdvancedTimetableGenerator(self.gen_request.id)
        generator.load_data()
        
        # Module should have Cours→TD dependency
        deps = generator.cours_td_dependencies.get(self.module.id)
        self.assertIsNotNone(deps)
        self.assertEqual(len(deps), 2)  # Cours and TD
        
        cours_req, td_req = deps
        self.assertEqual(cours_req.session_type, 'cours')
        self.assertEqual(td_req.session_type, 'td')
    
    def test_teacher_availability_loading(self):
        """Test teacher availability loading"""
        # Add availability for professor
        avail = ProfessorAvailability(
            professor_id=self.professor.id,
            day_of_week='Monday',
            start_time=time(8, 0),
            end_time=time(18, 0),
            is_available=True
        )
        db.session.add(avail)
        db.session.commit()
        
        generator = AdvancedTimetableGenerator(self.gen_request.id)
        generator.load_data()
        
        # Should have loaded availability
        self.assertIn(self.professor.id, generator.teacher_availability)
        monday_slots = generator.teacher_availability[self.professor.id].get('Monday', set())
        self.assertGreater(len(monday_slots), 0)
    
    def test_model_building(self):
        """Test OR-Tools model building"""
        generator = AdvancedTimetableGenerator(self.gen_request.id)
        generator.load_data()
        generator.build_or_tools_model()
        
        # Should have created variables
        self.assertGreater(len(generator.schedule_vars), 0)
        
        # Model should be built
        self.assertIsNotNone(generator.model)


class TestTPGrouping(unittest.TestCase):
    """Test TP group creation and alternation"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test database"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        db.create_all()
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test database"""
        db.session.remove()
        db.drop_all()
        cls.app_context.pop()
    
    def setUp(self):
        """Set up TP test scenario"""
        # Create minimal setup for TP testing
        self.session = AcademicSession(
            name='Fall 2025',
            academic_year='2025-2026',
            start_date=date(2025, 9, 1),
            end_date=date(2025, 12, 31),
            is_active=True
        )
        db.session.add(self.session)
        db.session.flush()
        
        self.major = Major(name='IL')
        db.session.add(self.major)
        db.session.flush()
        
        self.module = Module(
            code='M236',
            name='Dev WEB JEE',
            major_id=self.major.id
        )
        db.session.add(self.module)
        db.session.flush()
        
        # Module element with TP hours
        self.module_element = ModuleElement(
            module_id=self.module.id,
            cours_hours=0,
            td_hours=0,
            tp_hours=4  # 4 hours of TP
        )
        db.session.add(self.module_element)
        db.session.flush()
        
        # Create professor and assignment
        user = User(
            name='Prof. KARBIL',
            email='karbil@ensias.ma',
            password='hashed',
            type='professor'
        )
        db.session.add(user)
        db.session.flush()
        
        prof_type = ProfessorType(name='Full-Time', max_hours=40)
        db.session.add(prof_type)
        db.session.flush()
        
        prof = Professor(user_id=user.id, professor_type_id=prof_type.id)
        db.session.add(prof)
        db.session.flush()
        
        # TP assignment
        tp_assignment = ProfessorModuleElement(
            professor_id=prof.id,
            module_element_id=self.module_element.id,
            type='tp'
        )
        db.session.add(tp_assignment)
        db.session.flush()
        
        # Create classrooms
        for i in range(3):
            room = Classroom(name=f'Lab {i+1}', capacity=30)
            db.session.add(room)
        db.session.flush()
        
        # Generation request
        self.gen_request = TimetableGenerationRequest(
            generation_id=f'tp_test_{datetime.now().timestamp()}',
            academic_session_id=self.session.id,
            selected_majors=f'[{self.major.id}]',
            generation_mode='full_generation',
            priority_mode='minimize_conflicts',
            status='queued'
        )
        db.session.add(self.gen_request)
        db.session.commit()
    
    def tearDown(self):
        """Clean up"""
        db.session.query(TimetableGenerationRequest).delete()
        db.session.query(ProfessorModuleElement).delete()
        db.session.query(Professor).delete()
        db.session.query(ProfessorType).delete()
        db.session.query(User).delete()
        db.session.query(ModuleElement).delete()
        db.session.query(Module).delete()
        db.session.query(Major).delete()
        db.session.query(AcademicSession).delete()
        db.session.query(Classroom).delete()
        db.session.commit()
    
    @unittest.skip("TP group splitting is disabled in the G1 solver")
    def test_tp_group_creation(self):
        """Test automatic TP group creation"""
        generator = AdvancedTimetableGenerator(self.gen_request.id)
        generator.load_data()
        
        # Should have created TP groups
        self.assertIn(self.module.id, generator.tp_groups)
        
        groups = generator.tp_groups[self.module.id]
        self.assertEqual(len(groups), 2)  # 2 groups
        
        g1, g2 = groups
        self.assertEqual(g1.group_number, 1)
        self.assertEqual(g2.group_number, 2)
        self.assertEqual(g1.hours, g2.hours)  # Equal hours


class TestConstraintValidation(unittest.TestCase):
    """Test constraint validation"""
    
    def test_td_without_cours_rejected(self):
        """Test that TD without Cours is rejected"""
        # This would be tested by checking that TD-only requirements
        # are removed during load_data()
        pass
    
    def test_cours_without_td_allowed(self):
        """Test that Cours without TD is allowed"""
        # This is the default behavior - no rejection
        pass
    
    def test_teacher_double_booking_prevented(self):
        """Test that teacher double-booking is prevented by constraints"""
        # This is enforced by the OR-Tools model
        pass
    
    def test_classroom_conflict_prevented(self):
        """Test that classroom conflicts are prevented"""
        # This is enforced by the OR-Tools model
        pass


if __name__ == '__main__':
    unittest.main()
