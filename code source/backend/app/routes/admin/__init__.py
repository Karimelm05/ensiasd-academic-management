"""
Admin routes package
Contains all admin-related route blueprints
"""
from .admin_routes import admin_bp
from .academic_session_routes import academic_session_bp
from .major_routes import major_bp
from .classroom_routes import classroom_bp
from .module_routes import module_bp
from .element_routes import element_bp
from .module_element_routes import module_element_bp
from .professor_type_routes import professor_type_bp
from .professor_routes import professor_bp
from .professor_availability_routes import professor_availability_bp
from .student_routes import student_bp
from .teaching_assignment_routes import teaching_assignment_bp
from .scheduling_constraint_routes import scheduling_constraint_bp
from .timetable_generation_routes import timetable_generation_bp
from .event_routes import event_bp
from .event_schedule_routes import event_schedule_bp

__all__ = [
    'admin_bp',
    'academic_session_bp',
    'major_bp',
    'classroom_bp',
    'module_bp',
    'element_bp',
    'module_element_bp',
    'professor_type_bp',
    'professor_bp',
    'professor_availability_bp',
    'student_bp',
    'teaching_assignment_bp',
    'scheduling_constraint_bp',
    'timetable_generation_bp',
    'event_bp',
    'event_schedule_bp',
]
