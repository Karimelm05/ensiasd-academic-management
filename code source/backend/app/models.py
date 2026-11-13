from . import db
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Date,
    DateTime,
    Text,
    ForeignKey,
    Enum,
    Float,
    Time,
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone


class User(db.Model):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False)
    email = Column(String(128), unique=True, nullable=False)
    password = Column(String(256), nullable=False)
    type = Column(
        Enum('admin', 'professor', 'student', name='user_types'),
        nullable=False,
    )
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    admin = relationship('Admin', back_populates='user', uselist=False, cascade='all, delete-orphan')
    professor = relationship('Professor', back_populates='user', uselist=False, cascade='all, delete-orphan')
    student = relationship('Student', back_populates='user', uselist=False, cascade='all, delete-orphan')
    notifications = relationship('Notification', back_populates='user', cascade='all, delete-orphan')


class Admin(db.Model):
    __tablename__ = 'admins'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    department = Column(String(128))
    permissions = Column(String(256))

    user = relationship('User', back_populates='admin')


class Professor(db.Model):
    __tablename__ = 'professors'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    grade = Column(String(64))
    professor_type_id = Column(Integer, ForeignKey('professor_types.id'))
    office = Column(String(64))
    hiring_date = Column(Date)
    total_hours_assigned = Column(Float, default=0.0)
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship('User', back_populates='professor')
    professor_type = relationship(
        'ProfessorType', back_populates='professors'
    )
    availabilities = relationship(
        'ProfessorAvailability', back_populates='professor', cascade='all, delete-orphan'
    )
    assignments = relationship(
        'ProfessorModuleElement', back_populates='professor', cascade='all, delete-orphan'
    )
    supervised_events = relationship(
        'EventSchedule', back_populates='supervisor'
    )
    responsible_for_major = relationship(
        'Major', back_populates='responsible_for_major'
    )
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class Student(db.Model):
    __tablename__ = 'students'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    student_number = Column(String(64), unique=True)
    major_id = Column(Integer, ForeignKey('majors.id'))
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship('User', back_populates='student')
    major = relationship('Major', back_populates='students')
    enrollments = relationship('Enrollment', back_populates='student', cascade='all, delete-orphan')
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class ProfessorType(db.Model):
    __tablename__ = 'professor_types'
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False, unique=True)
    max_hours = Column(Integer, nullable=False)
    tp_hours_weight = Column(Float, default=1.0)
    cours_hours_weight = Column(Float, default=1.0)
    td_hours_weight = Column(Float, default=1.5)
    hourly_cost = Column(Float, default=0.0)
    is_vacataire = Column(Boolean, default=False)
    description = Column(Text)
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    professors = relationship('Professor', back_populates='professor_type', cascade='all, delete-orphan')
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class ProfessorAvailability(db.Model):
    __tablename__ = 'professor_availabilities'
    id = Column(Integer, primary_key=True)
    professor_id = Column(Integer, ForeignKey('professors.id'), nullable=False)
    day_of_week = Column(String(20))  # Monday, Tuesday, etc. (for recurring)
    specific_date = Column(Date)  # For specific date availability
    start_time = Column(Time)
    end_time = Column(Time)
    is_available = Column(Boolean, default=True)
    reason = Column(String(256))  # e.g., "Conference", "Vacation", "Research"
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    professor = relationship('Professor', back_populates='availabilities')


class AcademicSession(db.Model):
    __tablename__ = 'academic_sessions'
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False)
    academic_year = Column(String(20), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    is_active = Column(Boolean, default=False)
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])
    enrollments = relationship('Enrollment', back_populates='academic_session', cascade='all, delete-orphan')


class Major(db.Model):
    __tablename__ = 'majors'
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False)
    description = Column(Text)
    academic_year = Column(String(20))
    semester = Column(Integer)
    responsible_professor_id = Column(Integer, ForeignKey('professors.id'))
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    students = relationship('Student', back_populates='major', cascade='all, delete-orphan')
    modules = relationship('Module', back_populates='major', cascade='all, delete-orphan')
    responsible_for_major = relationship(
        'Professor', back_populates='responsible_for_major'
    )
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class Module(db.Model):
    __tablename__ = 'modules'
    id = Column(Integer, primary_key=True)
    code = Column(String(64), unique=True, nullable=False)
    name = Column(String(128), nullable=False)
    description = Column(Text)
    credits = Column(Integer)
    major_id = Column(Integer, ForeignKey('majors.id'))
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    major = relationship('Major', back_populates='modules')
    module_elements = relationship('ModuleElement', back_populates='module', cascade='all, delete-orphan')
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class Element(db.Model):
    __tablename__ = 'elements'
    id = Column(Integer, primary_key=True)
    code = Column(String(64), unique=True, nullable=False)
    name = Column(String(128), nullable=False)
    description = Column(Text)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    module_elements = relationship('ModuleElement', back_populates='element', cascade='all, delete-orphan')


class ModuleElement(db.Model):
    __tablename__ = 'module_elements'
    id = Column(Integer, primary_key=True)
    module_id = Column(Integer, ForeignKey('modules.id'), nullable=False)
    element_id = Column(Integer, ForeignKey('elements.id'), nullable=True)
    cours_hours = Column(Integer)
    td_hours = Column(Integer)
    tp_hours = Column(Integer)
    priority_level = Column(Integer, default=3)
    preferred_time_slot = Column(String(50))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    module = relationship('Module', back_populates='module_elements')
    element = relationship('Element', back_populates='module_elements')
    assignments = relationship(
        'ProfessorModuleElement', back_populates='module_element', cascade='all, delete-orphan'
    )
    enrollments = relationship('Enrollment', back_populates='module_element', cascade='all, delete-orphan')


class Classroom(db.Model):
    __tablename__ = 'classrooms'
    id = Column(Integer, primary_key=True)
    name = Column(String(64), unique=True, nullable=False)
    capacity = Column(Integer)
    building = Column(String(64))
    equipment = Column(Text)
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    schedules = relationship('Schedule', back_populates='room', cascade='all, delete-orphan')
    event_schedules = relationship('EventSchedule', back_populates='room', cascade='all, delete-orphan')
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class ProfessorModuleElement(db.Model):
    __tablename__ = 'professor_module_elements'
    id = Column(Integer, primary_key=True)
    module_element_id = Column(
        Integer,
        ForeignKey('module_elements.id'),
        nullable=False,
    )
    professor_id = Column(Integer, ForeignKey('professors.id'), nullable=False)
    type = Column(
        Enum('cours', 'td', 'tp', name='subject_types'), nullable=False
    )

    module_element = relationship(
        'ModuleElement', back_populates='assignments'
    )
    professor = relationship('Professor', back_populates='assignments')
    schedules = relationship(
        'Schedule', back_populates='professor_module_element', cascade='all, delete-orphan'
    )


class Schedule(db.Model):
    __tablename__ = 'schedules'
    id = Column(Integer, primary_key=True)
    date = Column(Date)
    start_time = Column(Time)
    end_time = Column(Time)
    time = Column(String(50))  # Kept for backward compatibility
    session_type = Column(
        Enum('cours', 'td', 'tp', name='session_types'),
        nullable=False
    )
    professor_module_element_id = Column(
        Integer, ForeignKey('professor_module_elements.id')
    )
    room_id = Column(Integer, ForeignKey('classrooms.id'))
    academic_session_id = Column(
        Integer,
        ForeignKey('academic_sessions.id')
    )
    
    # AI Generation Fields
    is_generated_by_ai = Column(Boolean, default=False)
    generation_id = Column(String(128))  # Links to TimetableGenerationRequest
    confidence_score = Column(Float)  # AI confidence: 0.0 - 1.0
    
    # Manual Override Fields
    manual_override = Column(Boolean, default=False)
    lock_status = Column(Boolean, default=False)  # Prevent AI from changing
    updated_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    
    status = Column(
        Enum(
            'scheduled',
            'published',
            'cancelled',
            'completed',
            name='schedule_statuses'
        ),
        default='scheduled'
    )
    
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    professor_module_element = relationship(
        'ProfessorModuleElement', back_populates='schedules'
    )
    room = relationship('Classroom', back_populates='schedules')
    academic_session = relationship('AcademicSession')
    updated_by = relationship('Admin', foreign_keys=[updated_by_admin_id])
    conflicts = relationship(
        'ScheduleConflict',
        foreign_keys='ScheduleConflict.schedule_id',
        back_populates='schedule',
        cascade='all, delete-orphan'
    )


class ScheduleConflict(db.Model):
    __tablename__ = 'schedule_conflicts'
    id = Column(Integer, primary_key=True)
    schedule_id = Column(Integer, ForeignKey('schedules.id'))
    conflicting_schedule_id = Column(Integer, ForeignKey('schedules.id'))
    
    conflict_type = Column(
        Enum(
            'professor_double_booking',
            'classroom_double_booking',
            'student_group_conflict',
            'professor_unavailable',
            'capacity_exceeded',
            'time_constraint_violation',
            name='conflict_types'
        ),
        nullable=False
    )
    severity = Column(
        Enum('critical', 'warning', 'info', name='severity_levels'),
        nullable=False,
        default='warning'
    )
    description = Column(Text)
    
    resolution_status = Column(
        Enum(
            'pending',
            'auto_resolved',
            'manually_resolved',
            'ignored',
            name='resolution_statuses'
        ),
        default='pending'
    )
    resolution_notes = Column(Text)
    resolved_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    resolved_at = Column(DateTime)
    
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    schedule = relationship(
        'Schedule', foreign_keys=[schedule_id], back_populates='conflicts'
    )
    conflicting_schedule = relationship(
        'Schedule', foreign_keys=[conflicting_schedule_id]
    )
    resolved_by = relationship('Admin', foreign_keys=[resolved_by_admin_id])




class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False)
    module_element_id = Column(
        Integer,
        ForeignKey('module_elements.id'),
        nullable=False,
    )
    academic_session_id = Column(
        Integer,
        ForeignKey('academic_sessions.id'),
        nullable=False,
    )
    status = Column(String(50))

    student = relationship('Student', back_populates='enrollments')
    module_element = relationship(
        'ModuleElement', back_populates='enrollments'
    )
    academic_session = relationship(
        'AcademicSession', back_populates='enrollments'
    )


class Event(db.Model):
    """
    PHASE 6: Enhanced Event Model
    Supports Exams, TP Sessions, Conferences, Workshops, Ceremonies
    """
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False)
    type = Column(String(50))
    date = Column(Date)
    status = Column(String(50))

    schedules = relationship('EventSchedule', back_populates='event')


class EventSchedule(db.Model):
    """
    PHASE 6: Enhanced Event Schedule Model
    Manages individual event sessions with capacity and conflict checking
    """
    __tablename__ = 'event_schedules'
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    
    # Schedule details
    date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    time = Column(String(50))  # Legacy format: "09:00 - 12:00"
    
    # Location
    room_id = Column(Integer, ForeignKey('classrooms.id'))
    
    # Supervision
    supervisor_id = Column(Integer, ForeignKey('professors.id'))
    
    # Capacity management
    capacity_needed = Column(Integer)
    registered_count = Column(Integer, default=0)
    
    # Conflict management
    blocks_regular_schedule = Column(Boolean, default=False)
    
    # Relationships
    event = relationship('Event', back_populates='schedules')
    room = relationship('Classroom', back_populates='event_schedules')
    supervisor = relationship('Professor', back_populates='supervised_events')


class Notification(db.Model):
    __tablename__ = 'notifications'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    title = Column(String(256))
    message = Column(Text)
    type = Column(String(50))
    is_read = Column(Boolean, default=False)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    user = relationship('User', back_populates='notifications')


# ===== PHASE 5: AI-Powered Timetable Generation Models =====


class SchedulingConstraint(db.Model):
    """Global constraints for timetable generation"""
    __tablename__ = 'scheduling_constraints'
    id = Column(Integer, primary_key=True)
    constraint_type = Column(
        Enum(
            'global',
            'professor',
            'classroom',
            'student_group',
            name='constraint_types'
        ),
        nullable=False
    )
    name = Column(String(128), nullable=False)
    description = Column(Text)
    
    # Global Constraints
    working_days = Column(String(256))  # JSON: ["Monday", "Tuesday", ...]
    time_slot_start = Column(Time)  # e.g., 08:00
    time_slot_end = Column(Time)  # e.g., 18:00
    break_time_start = Column(Time)  # e.g., 12:00
    break_time_end = Column(Time)  # e.g., 14:00
    session_duration_options = Column(String(128))  # JSON: [1.5, 2.0]
    max_daily_hours_student = Column(Float)  # e.g., 6.0
    min_break_between_sessions = Column(Float)  # e.g., 0.5 (30 min)
    
    # Constraint-specific rules (stored as JSON)
    rules = Column(Text)  # JSON for flexible rule storage
    
    is_active = Column(Boolean, default=True)
    priority = Column(Integer, default=5)  # 1-10, higher = more important
    
    created_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    
    created_by = relationship('Admin', foreign_keys=[created_by_admin_id])


class TimetableGenerationRequest(db.Model):
    """Tracks timetable generation requests and their settings"""
    __tablename__ = 'timetable_generation_requests'
    id = Column(Integer, primary_key=True)
    generation_id = Column(String(128), unique=True, nullable=False)  # UUID
    
    # Request Parameters
    academic_session_id = Column(
        Integer,
        ForeignKey('academic_sessions.id'),
        nullable=False
    )
    selected_majors = Column(Text)  # JSON: [1, 2, 3] or "all"
    generation_mode = Column(
        Enum(
            'full_generation',
            'partial_generation',
            'optimization',
            name='generation_modes'
        ),
        nullable=False
    )
    algorithm_choice = Column(
        Enum(
            'constraint_satisfaction',
            'genetic_algorithm',
            'ai_ml_hybrid',
            'or_tools',
            name='algorithm_choices'
        ),
        nullable=False,
        default='or_tools'
    )
    priority_mode = Column(
        Enum(
            'balance_workload',
            'minimize_conflicts',
            'cost_optimization',
            name='priority_modes'
        ),
        nullable=False
    )
    
    # Status and Results
    status = Column(
        Enum(
            'queued',
            'in_progress',
            'completed',
            'failed',
            'cancelled',
            name='generation_statuses'
        ),
        nullable=False,
        default='queued'
    )
    
    # Statistics
    total_schedules_created = Column(Integer, default=0)
    conflicts_resolved = Column(Integer, default=0)
    unresolved_conflicts = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)
    generation_time_seconds = Column(Float, default=0.0)
    
    # Error handling
    error_message = Column(Text)
    
    # Timestamps
    initiated_by_admin_id = Column(Integer, ForeignKey('admins.id'))
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    
    # Relationships
    academic_session = relationship('AcademicSession')
    initiated_by = relationship('Admin', foreign_keys=[initiated_by_admin_id])
    generation_logs = relationship(
        'TimetableGenerationDetailLog',
        back_populates='generation_request'
    )


class TimetableGenerationDetailLog(db.Model):
    """Detailed logs for each step of generation process"""
    __tablename__ = 'timetable_generation_detail_logs'
    id = Column(Integer, primary_key=True)
    generation_request_id = Column(
        Integer,
        ForeignKey('timetable_generation_requests.id'),
        nullable=False
    )
    
    step_name = Column(String(128))  # e.g., "Data Collection", "Validation"
    step_status = Column(String(50))  # success, failed, warning
    message = Column(Text)
    details = Column(Text)  # JSON for additional data
    
    created_at = Column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    
    generation_request = relationship(
        'TimetableGenerationRequest',
        back_populates='generation_logs'
    )
