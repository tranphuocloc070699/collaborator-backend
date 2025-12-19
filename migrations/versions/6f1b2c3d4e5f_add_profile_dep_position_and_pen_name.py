"""
add profile_dep_position and collaborator_pen_name tables

Revision ID: 6f1b2c3d4e5f
Revises: 899a40eefbaf
Create Date: 2025-08-26 08:36:00.000000
"""
import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = '6f1b2c3d4e5f'
down_revision = '899a40eefbaf'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # profile_dep_position
    op.create_table(
        'profile_dep_position',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('profile_id', sa.Integer(), nullable=False, index=True),
        sa.Column('department_id', sa.Integer(), nullable=False, index=True),
        sa.Column('position_id', sa.Integer(), nullable=False, index=True),
        sa.Column('is_primary', sa.Boolean(), nullable=True),
        sa.Column('label', sa.String(length=255), nullable=True),
        sa.Column('appointment_date', sa.Date(), nullable=True),
        sa.Column('expire_date', sa.Date(), nullable=True),
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
    )
    op.create_index('ix_pdp_profile_id', 'profile_dep_position', ['profile_id'])
    op.create_index('ix_pdp_department_id', 'profile_dep_position', ['department_id'])
    op.create_index('ix_pdp_position_id', 'profile_dep_position', ['position_id'])
    op.create_foreign_key('fk_pdp_profile', 'profile_dep_position', 'profile', ['profile_id'], ['id'])
    op.create_foreign_key('fk_pdp_department', 'profile_dep_position', 'department', ['department_id'], ['id'])
    op.create_foreign_key('fk_pdp_position', 'profile_dep_position', 'position', ['position_id'], ['id'])

    # collaborator_pen_name
    op.create_table(
        'collaborator_pen_name',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('collaborator_id', sa.Integer(), nullable=False, index=True),
        sa.Column('name', sa.String(length=255), nullable=False, index=True),
        mysql_engine='InnoDB',
        mysql_charset='utf8mb4',
    )
    op.create_unique_constraint('uq_collaborator_pen_name', 'collaborator_pen_name', ['collaborator_id', 'name'])
    op.create_index('ix_cpn_collaborator_id', 'collaborator_pen_name', ['collaborator_id'])
    op.create_index('ix_cpn_name', 'collaborator_pen_name', ['name'])
    op.create_foreign_key('fk_cpn_collaborator', 'collaborator_pen_name', 'collaborator', ['collaborator_id'], ['id'])


def downgrade() -> None:
    # collaborator_pen_name
    op.drop_constraint('fk_cpn_collaborator', 'collaborator_pen_name', type_='foreignkey')
    op.drop_index('ix_cpn_name', table_name='collaborator_pen_name')
    op.drop_index('ix_cpn_collaborator_id', table_name='collaborator_pen_name')
    op.drop_constraint('uq_collaborator_pen_name', 'collaborator_pen_name', type_='unique')
    op.drop_table('collaborator_pen_name')

    # profile_dep_position
    op.drop_constraint('fk_pdp_position', 'profile_dep_position', type_='foreignkey')
    op.drop_constraint('fk_pdp_department', 'profile_dep_position', type_='foreignkey')
    op.drop_constraint('fk_pdp_profile', 'profile_dep_position', type_='foreignkey')
    op.drop_index('ix_pdp_position_id', table_name='profile_dep_position')
    op.drop_index('ix_pdp_department_id', table_name='profile_dep_position')
    op.drop_index('ix_pdp_profile_id', table_name='profile_dep_position')
    op.drop_table('profile_dep_position')
