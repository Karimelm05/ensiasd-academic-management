"""
Phase 5 Data Seeder: AI-Powered Timetable Generation

This script creates sample data for Phase 5 features:
- Scheduling Constraints (global, professor, classroom, student_group)
- Timetable Generation Requests (with logs)

Usage:
    python seed_phase5_data.py
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import json

# Ensure backend package is importable when running this script directly
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db
from app.models import (
    SchedulingConstraint, TimetableGenerationRequest, 
    TimetableGenerationDetailLog, Admin, AcademicSession
)


def seed_phase5_data():
    """Seed Phase 5 specific data."""
    app = create_app('development')
    
    with app.app_context():
        print("Starting Phase 5 data seeding...")
        
        # Get admin and academic session for foreign keys
        admin = Admin.query.first()
        academic_session = AcademicSession.query.first()
        
        if not admin:
            print("   ⚠ No admin found. Please run seed_admin_data.py first!")
            return
        if not academic_session:
            print("   ⚠ No academic session found. Please run seed_academic_session.py first!")
            return
        
        # 1. Create Scheduling Constraints
        print("\n1. Creating Scheduling Constraints...")
        
        # Global Constraint
        global_constraint = SchedulingConstraint.query.filter_by(
            constraint_type='global', 
            name='Default Global Constraints'
        ).first()
        
        if not global_constraint:
            global_constraint = SchedulingConstraint(
                constraint_type='global',
                name='Default Global Constraints',
                description='Default scheduling constraints for the entire system',
                working_days='["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]',
                time_slot_start='08:00',
                time_slot_end='18:00',
                break_time_start='12:00',
                break_time_end='14:00',
                session_duration_options='[1.5, 2.0]',
                max_daily_hours_student=6.0,
                min_break_between_sessions=0.5,
                rules='{"max_consecutive_hours": 4.0, "preferred_start_time": "09:00"}',
                is_active=True,
                priority=10,
                created_by_admin_id=admin.id,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.session.add(global_constraint)
            print("   ✓ Created global constraint")
        else:
            print("   ✓ Global constraint already exists")
        
        # Professor Constraint
        professor_constraint = SchedulingConstraint.query.filter_by(
            constraint_type='professor',
            name='Professor Work Hours Limit'
        ).first()
        
        if not professor_constraint:
            professor_constraint = SchedulingConstraint(
                constraint_type='professor',
                name='Professor Work Hours Limit',
                description='Limit maximum teaching hours per professor per week',
                working_days='["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]',
                time_slot_start='08:00',
                time_slot_end='18:00',
                rules='{"max_weekly_hours": 20, "max_daily_hours": 6, "min_break_hours": 1.0}',
                is_active=True,
                priority=8,
                created_by_admin_id=admin.id,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.session.add(professor_constraint)
            print("   ✓ Created professor constraint")
        else:
            print("   ✓ Professor constraint already exists")
        
        # Classroom Constraint
        classroom_constraint = SchedulingConstraint.query.filter_by(
            constraint_type='classroom',
            name='Classroom Capacity Rules'
        ).first()
        
        if not classroom_constraint:
            classroom_constraint = SchedulingConstraint(
                constraint_type='classroom',
                name='Classroom Capacity Rules',
                description='Ensure classroom capacity matches student group size',
                rules='{"min_capacity_buffer": 5, "preferred_utilization": 0.8, "max_utilization": 0.95}',
                is_active=True,
                priority=7,
                created_by_admin_id=admin.id,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.session.add(classroom_constraint)
            print("   ✓ Created classroom constraint")
        else:
            print("   ✓ Classroom constraint already exists")
        
        # Student Group Constraint
        student_constraint = SchedulingConstraint.query.filter_by(
            constraint_type='student_group',
            name='Student Schedule Balance'
        ).first()
        
        if not student_constraint:
            student_constraint = SchedulingConstraint(
                constraint_type='student_group',
                name='Student Schedule Balance',
                description='Balance student schedules throughout the week',
                max_daily_hours_student=6.0,
                min_break_between_sessions=0.5,
                rules='{"max_consecutive_sessions": 3, "min_days_per_week": 4, "avoid_single_session_days": true}',
                is_active=True,
                priority=9,
                created_by_admin_id=admin.id,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.session.add(student_constraint)
            print("   ✓ Created student group constraint")
        else:
            print("   ✓ Student group constraint already exists")
        
        db.session.commit()
        
        # 2. Create Sample Timetable Generation Requests
        print("\n2. Creating Sample Timetable Generation Requests...")
        
        # Completed Generation Request
        completed_request = TimetableGenerationRequest.query.filter_by(
            generation_id='550e8400-e29b-41d4-a716-446655440001'
        ).first()
        
        if not completed_request:
            completed_request = TimetableGenerationRequest(
                generation_id='550e8400-e29b-41d4-a716-446655440001',
                academic_session_id=academic_session.id,
                selected_majors=json.dumps([1]),  # Single major ID
                generation_mode='full_generation',
                algorithm_choice='or_tools',
                priority_mode='balance_workload',
                status='completed',
                total_schedules_created=342,
                conflicts_resolved=28,
                unresolved_conflicts=3,
                success_rate=91.2,
                generation_time_seconds=47.3,
                initiated_by_admin_id=admin.id,
                started_at=datetime.now() - timedelta(hours=2),
                completed_at=datetime.now() - timedelta(hours=1, minutes=59),
                created_at=datetime.now() - timedelta(hours=2)
            )
            db.session.add(completed_request)
            db.session.flush()  # Get the ID for logs
            
            # Add detail logs for completed request
            logs = [
                TimetableGenerationDetailLog(
                    generation_request_id=completed_request.id,
                    step_name='Data Collection',
                    step_status='success',
                    message='Collected data for 342 sessions across 5 majors',
                    details=json.dumps({
                        'majors_count': 5,
                        'professors_count': 12,
                        'classrooms_count': 15,
                        'sessions_count': 342
                    }),
                    created_at=datetime.now() - timedelta(hours=2)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=completed_request.id,
                    step_name='Constraint Validation',
                    step_status='success',
                    message='All constraints validated successfully',
                    details=json.dumps({
                        'global_constraints': 1,
                        'professor_constraints': 1,
                        'classroom_constraints': 1,
                        'validation_passed': True
                    }),
                    created_at=datetime.now() - timedelta(hours=1, minutes=59)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=completed_request.id,
                    step_name='Model Building',
                    step_status='success',
                    message='CP-SAT model built with 1,368 variables and 4,892 constraints',
                    details=json.dumps({
                        'variables_count': 1368,
                        'constraints_count': 4892,
                        'model_type': 'CP-SAT'
                    }),
                    created_at=datetime.now() - timedelta(hours=1, minutes=58)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=completed_request.id,
                    step_name='Solving',
                    step_status='success',
                    message='Solution found in 45.7 seconds with OPTIMAL status',
                    details=json.dumps({
                        'solve_time_seconds': 45.7,
                        'status': 'OPTIMAL',
                        'objective_value': 0.912
                    }),
                    created_at=datetime.now() - timedelta(hours=1, minutes=59, seconds=13)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=completed_request.id,
                    step_name='Schedule Creation',
                    step_status='success',
                    message='Created 342 schedules in database',
                    details=json.dumps({
                        'schedules_created': 342,
                        'ai_generated': True
                    }),
                    created_at=datetime.now() - timedelta(hours=1, minutes=59, seconds=2)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=completed_request.id,
                    step_name='Conflict Detection',
                    step_status='warning',
                    message='Detected 3 unresolved conflicts (all low severity)',
                    details=json.dumps({
                        'conflicts_detected': 31,
                        'conflicts_resolved': 28,
                        'conflicts_unresolved': 3,
                        'critical_conflicts': 0
                    }),
                    created_at=datetime.now() - timedelta(hours=1, minutes=59, seconds=1)
                )
            ]
            
            for log in logs:
                db.session.add(log)
            
            print("   ✓ Created completed generation request with logs")
        else:
            print("   ✓ Completed generation request already exists")
        
        # In-Progress Generation Request
        in_progress_request = TimetableGenerationRequest.query.filter_by(
            generation_id='550e8400-e29b-41d4-a716-446655440002'
        ).first()
        
        if not in_progress_request:
            in_progress_request = TimetableGenerationRequest(
                generation_id='550e8400-e29b-41d4-a716-446655440002',
                academic_session_id=academic_session.id,
                selected_majors=json.dumps([2]),  # Single major ID
                generation_mode='partial_generation',
                algorithm_choice='or_tools',
                priority_mode='minimize_conflicts',
                status='in_progress',
                total_schedules_created=0,
                conflicts_resolved=0,
                unresolved_conflicts=0,
                success_rate=0.0,
                generation_time_seconds=0.0,
                initiated_by_admin_id=admin.id,
                started_at=datetime.now() - timedelta(minutes=5),
                created_at=datetime.now() - timedelta(minutes=5)
            )
            db.session.add(in_progress_request)
            db.session.flush()
            
            # Add detail logs for in-progress request
            logs = [
                TimetableGenerationDetailLog(
                    generation_request_id=in_progress_request.id,
                    step_name='Data Collection',
                    step_status='success',
                    message='Collected data for 215 sessions across 3 majors',
                    details=json.dumps({
                        'majors_count': 3,
                        'professors_count': 8,
                        'classrooms_count': 12,
                        'sessions_count': 215
                    }),
                    created_at=datetime.now() - timedelta(minutes=5)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=in_progress_request.id,
                    step_name='Constraint Validation',
                    step_status='success',
                    message='Validating constraints...',
                    details=json.dumps({
                        'progress': 'validating'
                    }),
                    created_at=datetime.now() - timedelta(minutes=4)
                )
            ]
            
            for log in logs:
                db.session.add(log)
            
            print("   ✓ Created in-progress generation request with logs")
        else:
            print("   ✓ In-progress generation request already exists")
        
        # Failed Generation Request
        failed_request = TimetableGenerationRequest.query.filter_by(
            generation_id='550e8400-e29b-41d4-a716-446655440003'
        ).first()
        
        if not failed_request:
            failed_request = TimetableGenerationRequest(
                generation_id='550e8400-e29b-41d4-a716-446655440003',
                academic_session_id=academic_session.id,
                selected_majors=json.dumps([3]),  # Single major ID
                generation_mode='optimization',
                algorithm_choice='or_tools',
                priority_mode='cost_optimization',
                status='failed',
                total_schedules_created=0,
                conflicts_resolved=0,
                unresolved_conflicts=0,
                success_rate=0.0,
                generation_time_seconds=12.5,
                error_message='Insufficient classrooms available for major Computer Science. Required: 8, Available: 5',
                initiated_by_admin_id=admin.id,
                started_at=datetime.now() - timedelta(days=1),
                completed_at=datetime.now() - timedelta(days=1) + timedelta(seconds=12),
                created_at=datetime.now() - timedelta(days=1)
            )
            db.session.add(failed_request)
            db.session.flush()
            
            # Add detail logs for failed request
            logs = [
                TimetableGenerationDetailLog(
                    generation_request_id=failed_request.id,
                    step_name='Data Collection',
                    step_status='success',
                    message='Collected data for 127 sessions for Computer Science major',
                    details=json.dumps({
                        'majors_count': 1,
                        'professors_count': 4,
                        'classrooms_count': 5,
                        'sessions_count': 127
                    }),
                    created_at=datetime.now() - timedelta(days=1)
                ),
                TimetableGenerationDetailLog(
                    generation_request_id=failed_request.id,
                    step_name='Constraint Validation',
                    step_status='failed',
                    message='Constraint validation failed: Insufficient resources',
                    details=json.dumps({
                        'error': 'Insufficient classrooms',
                        'required_classrooms': 8,
                        'available_classrooms': 5,
                        'recommendation': 'Add more classrooms or reduce concurrent sessions'
                    }),
                    created_at=datetime.now() - timedelta(days=1) + timedelta(seconds=10)
                )
            ]
            
            for log in logs:
                db.session.add(log)
            
            print("   ✓ Created failed generation request with logs")
        else:
            print("   ✓ Failed generation request already exists")
        
        db.session.commit()
        print("\nPhase 5 data seeding completed successfully!")


if __name__ == '__main__':
    seed_phase5_data()
