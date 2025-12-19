"""
add parent_id to department (self-referencing FK)

Revision ID: 6f1b2c3d4e61
Revises: 6f1b2c3d4e60
Create Date: 2025-08-26 09:22:30.000000
"""
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = '6f1b2c3d4e61'
down_revision = '6f1b2c3d4e60'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('department', sa.Column('parent_id', sa.Integer(), nullable=True))
    op.create_index('ix_department_parent_id', 'department', ['parent_id'])
    op.create_foreign_key('fk_department_parent', 'department', 'department', ['parent_id'], ['id'])


def downgrade() -> None:
    op.drop_constraint('fk_department_parent', 'department', type_='foreignkey')
    op.drop_index('ix_department_parent_id', table_name='department')
    op.drop_column('department', 'parent_id')
