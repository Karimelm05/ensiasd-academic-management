"""Phase 4 implementation

Revision ID: c3d6e897fg2c
Revises: b2f5c896de1b
Create Date: 2025-12-13

"""
from alembic import op


# revision identifiers, used by Alembic.
revision = 'c3d6e897fg2c'
down_revision = 'b2f5c896de1b'
branch_labels = None
depends_on = None


def upgrade():
    # The professor_module_elements table already exists from Phase 3
    # This migration adds indexes for better query performance
    
    # Add index for faster lookups by professor
    op.create_index(
        'ix_professor_module_elements_professor_id',
        'professor_module_elements',
        ['professor_id'],
        unique=False
    )
    
    # Add index for faster lookups by module_element
    op.create_index(
        'ix_professor_module_elements_module_element_id',
        'professor_module_elements',
        ['module_element_id'],
        unique=False
    )
    
    # Add composite index for checking duplicate assignments
    op.create_index(
        'ix_professor_module_elements_unique_assignment',
        'professor_module_elements',
        ['professor_id', 'module_element_id', 'type'],
        unique=False
    )


def downgrade():
    op.drop_index(
        'ix_professor_module_elements_unique_assignment',
        table_name='professor_module_elements'
    )
    op.drop_index(
        'ix_professor_module_elements_module_element_id',
        table_name='professor_module_elements'
    )
    op.drop_index(
        'ix_professor_module_elements_professor_id',
        table_name='professor_module_elements'
    )
