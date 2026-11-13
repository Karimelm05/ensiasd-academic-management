"""Phase 5: AI-Powered Timetable Generation

Revision ID: d4f6g908hj3d
Revises: c3d6e897fg2c
Create Date: 2025-12-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = 'd4f6g908hj3d'
down_revision = 'c3d6e897fg2c'
branch_labels = None
depends_on = None


def upgrade():
    # Create scheduling_constraints table
    op.create_table(
        'scheduling_constraints',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('constraint_type', sa.Enum('global', 'professor', 'classroom', 'student_group', name='constraint_types'), nullable=False),
        sa.Column('name', sa.String(128), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('working_days', sa.String(256), nullable=True),
        sa.Column('time_slot_start', sa.Time(), nullable=True),
        sa.Column('time_slot_end', sa.Time(), nullable=True),
        sa.Column('break_time_start', sa.Time(), nullable=True),
        sa.Column('break_time_end', sa.Time(), nullable=True),
        sa.Column('session_duration_options', sa.String(128), nullable=True),
        sa.Column('max_daily_hours_student', sa.Float(), nullable=True),
        sa.Column('min_break_between_sessions', sa.Float(), nullable=True),
        sa.Column('rules', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True, default=True),
        sa.Column('priority', sa.Integer(), nullable=True, default=5),
        sa.Column('created_by_admin_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['created_by_admin_id'], ['admins.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create timetable_generation_requests table
    op.create_table(
        'timetable_generation_requests',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('generation_id', sa.String(128), nullable=False),
        sa.Column('academic_session_id', sa.Integer(), nullable=False),
        sa.Column('selected_majors', sa.Text(), nullable=True),
        sa.Column('generation_mode', sa.Enum('full_generation', 'partial_generation', 'optimization', name='generation_modes'), nullable=False),
        sa.Column('algorithm_choice', sa.Enum('constraint_satisfaction', 'genetic_algorithm', 'ai_ml_hybrid', 'or_tools', name='algorithm_choices'), nullable=False),
        sa.Column('priority_mode', sa.Enum('balance_workload', 'minimize_conflicts', 'cost_optimization', name='priority_modes'), nullable=False),
        sa.Column('status', sa.Enum('queued', 'in_progress', 'completed', 'failed', 'cancelled', name='generation_statuses'), nullable=False),
        sa.Column('total_schedules_created', sa.Integer(), nullable=True, default=0),
        sa.Column('conflicts_resolved', sa.Integer(), nullable=True, default=0),
        sa.Column('unresolved_conflicts', sa.Integer(), nullable=True, default=0),
        sa.Column('success_rate', sa.Float(), nullable=True, default=0.0),
        sa.Column('generation_time_seconds', sa.Float(), nullable=True, default=0.0),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('initiated_by_admin_id', sa.Integer(), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['academic_session_id'], ['academic_sessions.id'], ),
        sa.ForeignKeyConstraint(['initiated_by_admin_id'], ['admins.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('generation_id')
    )
    
    # Create timetable_generation_detail_logs table
    op.create_table(
        'timetable_generation_detail_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('generation_request_id', sa.Integer(), nullable=False),
        sa.Column('step_name', sa.String(128), nullable=True),
        sa.Column('step_status', sa.String(50), nullable=True),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('details', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['generation_request_id'], ['timetable_generation_requests.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Update schedules table with new columns
    op.add_column('schedules', sa.Column('start_time', sa.Time(), nullable=True))
    op.add_column('schedules', sa.Column('end_time', sa.Time(), nullable=True))
    op.add_column('schedules', sa.Column('session_type', sa.Enum('cours', 'td', 'tp', name='session_types'), nullable=True))
    op.add_column('schedules', sa.Column('academic_session_id', sa.Integer(), nullable=True))
    op.add_column('schedules', sa.Column('is_generated_by_ai', sa.Boolean(), nullable=True, default=False))
    op.add_column('schedules', sa.Column('generation_id', sa.String(128), nullable=True))
    op.add_column('schedules', sa.Column('confidence_score', sa.Float(), nullable=True))
    op.add_column('schedules', sa.Column('manual_override', sa.Boolean(), nullable=True, default=False))
    op.add_column('schedules', sa.Column('lock_status', sa.Boolean(), nullable=True, default=False))
    op.add_column('schedules', sa.Column('updated_by_admin_id', sa.Integer(), nullable=True))
    op.add_column('schedules', sa.Column('created_at', sa.DateTime(), nullable=True))
    op.add_column('schedules', sa.Column('updated_at', sa.DateTime(), nullable=True))
    
    # Add foreign keys for new schedule columns
    op.create_foreign_key(None, 'schedules', 'academic_sessions', ['academic_session_id'], ['id'])
    op.create_foreign_key(None, 'schedules', 'admins', ['updated_by_admin_id'], ['id'])
    
    # Alter schedule status to use enum
    op.alter_column('schedules', 'status',
                    existing_type=sa.String(50),
                    type_=sa.Enum('scheduled', 'published', 'cancelled', 'completed', name='schedule_statuses'),
                    existing_nullable=True)
    
    # Update schedule_conflicts table
    op.add_column('schedule_conflicts', sa.Column('conflicting_schedule_id', sa.Integer(), nullable=True))
    op.add_column('schedule_conflicts', sa.Column('description', sa.Text(), nullable=True))
    op.add_column('schedule_conflicts', sa.Column('resolution_status', sa.Enum('pending', 'auto_resolved', 'manually_resolved', 'ignored', name='resolution_statuses'), nullable=True))
    op.add_column('schedule_conflicts', sa.Column('resolution_notes', sa.Text(), nullable=True))
    op.add_column('schedule_conflicts', sa.Column('resolved_by_admin_id', sa.Integer(), nullable=True))
    op.add_column('schedule_conflicts', sa.Column('resolved_at', sa.DateTime(), nullable=True))
    op.add_column('schedule_conflicts', sa.Column('created_at', sa.DateTime(), nullable=True))
    
    # Add foreign keys for schedule_conflicts
    op.create_foreign_key(None, 'schedule_conflicts', 'schedules', ['conflicting_schedule_id'], ['id'])
    op.create_foreign_key(None, 'schedule_conflicts', 'admins', ['resolved_by_admin_id'], ['id'])
    
    # Alter schedule_conflicts columns to use enums
    op.alter_column('schedule_conflicts', 'type',
                    new_column_name='conflict_type',
                    existing_type=sa.String(50),
                    type_=sa.Enum('professor_double_booking', 'classroom_double_booking', 'student_group_conflict', 'professor_unavailable', 'capacity_exceeded', 'time_constraint_violation', name='conflict_types'),
                    existing_nullable=True)
    
    op.alter_column('schedule_conflicts', 'severity',
                    existing_type=sa.String(50),
                    type_=sa.Enum('critical', 'warning', 'info', name='severity_levels'),
                    existing_nullable=True)
    
    # Update notifications table
    op.add_column('notifications', sa.Column('message', sa.Text(), nullable=True))
    op.add_column('notifications', sa.Column('created_at', sa.DateTime(), nullable=True))
    
    # Drop old timetable_generation_logs table if exists
    op.execute("DROP TABLE IF EXISTS timetable_generation_logs")


def downgrade():
    # Remove columns from notifications
    op.drop_column('notifications', 'created_at')
    op.drop_column('notifications', 'message')
    
    # Remove foreign keys and columns from schedule_conflicts
    op.drop_constraint(None, 'schedule_conflicts', type_='foreignkey')
    op.drop_column('schedule_conflicts', 'resolved_at')
    op.drop_column('schedule_conflicts', 'resolved_by_admin_id')
    op.drop_column('schedule_conflicts', 'resolution_notes')
    op.drop_column('schedule_conflicts', 'resolution_status')
    op.drop_column('schedule_conflicts', 'description')
    op.drop_column('schedule_conflicts', 'conflicting_schedule_id')
    op.drop_column('schedule_conflicts', 'created_at')
    
    # Revert schedule_conflicts columns
    op.alter_column('schedule_conflicts', 'conflict_type',
                    new_column_name='type',
                    existing_type=sa.Enum('professor_double_booking', 'classroom_double_booking', 'student_group_conflict', 'professor_unavailable', 'capacity_exceeded', 'time_constraint_violation', name='conflict_types'),
                    type_=sa.String(50),
                    existing_nullable=True)
    
    op.alter_column('schedule_conflicts', 'severity',
                    existing_type=sa.Enum('critical', 'warning', 'info', name='severity_levels'),
                    type_=sa.String(50),
                    existing_nullable=True)
    
    # Remove foreign keys and columns from schedules
    op.drop_constraint(None, 'schedules', type_='foreignkey')
    op.drop_column('schedules', 'updated_at')
    op.drop_column('schedules', 'created_at')
    op.drop_column('schedules', 'updated_by_admin_id')
    op.drop_column('schedules', 'lock_status')
    op.drop_column('schedules', 'manual_override')
    op.drop_column('schedules', 'confidence_score')
    op.drop_column('schedules', 'generation_id')
    op.drop_column('schedules', 'is_generated_by_ai')
    op.drop_column('schedules', 'academic_session_id')
    op.drop_column('schedules', 'session_type')
    op.drop_column('schedules', 'end_time')
    op.drop_column('schedules', 'start_time')
    
    # Revert schedule status
    op.alter_column('schedules', 'status',
                    existing_type=sa.Enum('scheduled', 'published', 'cancelled', 'completed', name='schedule_statuses'),
                    type_=sa.String(50),
                    existing_nullable=True)
    
    # Drop new tables
    op.drop_table('timetable_generation_detail_logs')
    op.drop_table('timetable_generation_requests')
    op.drop_table('scheduling_constraints')
