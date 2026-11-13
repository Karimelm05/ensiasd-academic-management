"""Merge heads: cb7e222b9273 and e5g7h019ik4e

Revision ID: f8h9i020jl5f
Revises: cb7e222b9273, e5g7h019ik4e
Create Date: 2025-12-15 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f8h9i020jl5f'
down_revision = ('cb7e222b9273', 'e5g7h019ik4e')
branch_labels = None
depends_on = None


def upgrade():
    # Merge revision - no changes needed
    pass


def downgrade():
    # Merge revision - no changes needed
    pass
