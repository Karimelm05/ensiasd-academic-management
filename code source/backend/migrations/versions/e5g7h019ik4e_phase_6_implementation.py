"""phase 6 implementation

Revision ID: e5g7h019ik4e
Revises: d4f6g908hj3d
Create Date: 2024-01-15 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = 'e5g7h019ik4e'
down_revision = 'd4f6g908hj3d'
branch_labels = None
depends_on = None


def upgrade():
    """
    Phase 6: Event Management (Exams, TPs, Conferences)
    
    This migration enhances the Event and EventSchedule tables to support:
    - Multiple event types (Exam, TP Session, Conference, Workshop, Ceremony)
    - Module linkage for academic events
    - Capacity management for event sessions
    - Conflict detection with regular schedules
    """
    
    # ===== Enhance events table =====
    # Rename 'type' column to 'event_type' and convert to ENUM
    op.execute("""
        ALTER TABLE events 
        CHANGE COLUMN `type` `event_type` ENUM(
            'exam', 
            'tp_session', 
            'conference', 
            'workshop', 
            'ceremony'
        ) NOT NULL DEFAULT 'conference'
    """)
    
    # Add description column
    op.add_column('events', 
        sa.Column('description', sa.Text(), nullable=True)
    )
    
    # Add module_element_id for linking exams/TP sessions to course elements
    op.add_column('events',
        sa.Column('module_element_id', sa.Integer(), nullable=True)
    )
    op.create_index(
        op.f('ix_events_module_element_id'), 
        'events', 
        ['module_element_id'], 
        unique=False
    )
    op.create_foreign_key(
        'fk_events_module_element_id',
        'events', 'module_elements',
        ['module_element_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add academic_session_id for filtering events by session
    op.add_column('events',
        sa.Column('academic_session_id', sa.Integer(), nullable=True)
    )
    op.create_index(
        op.f('ix_events_academic_session_id'),
        'events',
        ['academic_session_id'],
        unique=False
    )
    op.create_foreign_key(
        'fk_events_academic_session_id',
        'events', 'academic_sessions',
        ['academic_session_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add participant_type to specify who should attend
    op.add_column('events',
        sa.Column('participant_type', 
            sa.Enum('students', 'professors', 'all', 'external', name='participant_type_enum'),
            nullable=False,
            server_default='students'
        )
    )
    
    # ===== Enhance event_schedules table =====
    # Add start_time and end_time for precise scheduling
    op.add_column('event_schedules',
        sa.Column('start_time', sa.Time(), nullable=False, server_default='08:00:00')
    )
    op.add_column('event_schedules',
        sa.Column('end_time', sa.Time(), nullable=False, server_default='10:00:00')
    )
    
    # Add capacity management fields
    op.add_column('event_schedules',
        sa.Column('capacity_needed', sa.Integer(), nullable=True)
    )
    op.add_column('event_schedules',
        sa.Column('registered_count', sa.Integer(), nullable=False, server_default='0')
    )
    
    # Add blocks_regular_schedule flag for conflict handling
    op.add_column('event_schedules',
        sa.Column('blocks_regular_schedule', sa.Boolean(), nullable=False, server_default='1')
    )
    
    # Add supervisor_id for event supervision
    op.add_column('event_schedules',
        sa.Column('supervisor_id', sa.Integer(), nullable=True)
    )
    op.create_index(
        op.f('ix_event_schedules_supervisor_id'),
        'event_schedules',
        ['supervisor_id'],
        unique=False
    )
    op.create_foreign_key(
        'fk_event_schedules_supervisor_id',
        'event_schedules', 'professors',
        ['supervisor_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add classroom_id for room assignment
    op.add_column('event_schedules',
        sa.Column('classroom_id', sa.Integer(), nullable=True)
    )
    op.create_index(
        op.f('ix_event_schedules_classroom_id'),
        'event_schedules',
        ['classroom_id'],
        unique=False
    )
    op.create_foreign_key(
        'fk_event_schedules_classroom_id',
        'event_schedules', 'classrooms',
        ['classroom_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add notes field for additional information
    op.add_column('event_schedules',
        sa.Column('notes', sa.Text(), nullable=True)
    )


def downgrade():
    """
    Rollback Phase 6 changes
    """
    
    # ===== Rollback event_schedules changes =====
    op.drop_column('event_schedules', 'notes')
    
    op.drop_constraint('fk_event_schedules_classroom_id', 'event_schedules', type_='foreignkey')
    op.drop_index(op.f('ix_event_schedules_classroom_id'), table_name='event_schedules')
    op.drop_column('event_schedules', 'classroom_id')
    
    op.drop_constraint('fk_event_schedules_supervisor_id', 'event_schedules', type_='foreignkey')
    op.drop_index(op.f('ix_event_schedules_supervisor_id'), table_name='event_schedules')
    op.drop_column('event_schedules', 'supervisor_id')
    
    op.drop_column('event_schedules', 'blocks_regular_schedule')
    op.drop_column('event_schedules', 'registered_count')
    op.drop_column('event_schedules', 'capacity_needed')
    op.drop_column('event_schedules', 'end_time')
    op.drop_column('event_schedules', 'start_time')
    
    # ===== Rollback events changes =====
    op.drop_column('events', 'participant_type')
    
    op.drop_constraint('fk_events_academic_session_id', 'events', type_='foreignkey')
    op.drop_index(op.f('ix_events_academic_session_id'), table_name='events')
    op.drop_column('events', 'academic_session_id')
    
    op.drop_constraint('fk_events_module_element_id', 'events', type_='foreignkey')
    op.drop_index(op.f('ix_events_module_element_id'), table_name='events')
    op.drop_column('events', 'module_element_id')
    
    op.drop_column('events', 'description')
    
    # Restore original event_type enum
    op.execute("""
        ALTER TABLE events 
        MODIFY COLUMN event_type ENUM('conference', 'workshop', 'ceremony') 
        NOT NULL DEFAULT 'conference'
    """)
