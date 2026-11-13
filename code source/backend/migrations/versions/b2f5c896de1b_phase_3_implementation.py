"""Phase 3: Student Management Implementation

Revision ID: b2f5c896de1b
Revises: a1e4b787fe0a
Create Date: 2025-12-13 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import text


# revision identifiers, used by Alembic.
revision = 'b2f5c896de1b'
down_revision = 'a1e4b787fe0a'
branch_labels = None
depends_on = None


def upgrade():
    # Add created_by_admin_id, created_at, and updated_at to students table
    with op.batch_alter_table('students', schema=None) as batch_op:
        batch_op.add_column(sa.Column('created_by_admin_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column('updated_at', sa.DateTime(), nullable=True))
        batch_op.create_foreign_key('fk_students_created_by_admin', 'admins', ['created_by_admin_id'], ['id'])


def downgrade():
    # Remove the added columns from students table
    with op.batch_alter_table('students', schema=None) as batch_op:
        batch_op.drop_constraint('fk_students_created_by_admin', type_='foreignkey')
        batch_op.drop_column('updated_at')
        batch_op.drop_column('created_at')
        batch_op.drop_column('created_by_admin_id')
