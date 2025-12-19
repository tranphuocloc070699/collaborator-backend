"""
backfill profile_dep_position and collaborator_pen_name from JSON columns

Revision ID: 6f1b2c3d4e60
Revises: 6f1b2c3d4e5f
Create Date: 2025-08-26 08:39:40.000000
"""
from datetime import datetime
from typing import Any

import sqlalchemy as sa
from alembic import op
from sqlalchemy import text

# revision identifiers, used by Alembic.
revision = '6f1b2c3d4e60'
down_revision = '6f1b2c3d4e5f'
branch_labels = None
depends_on = None


def _parse_date(val):
    if not val:
        return None
    if isinstance(val, (datetime,)):
        return val.date()
    if isinstance(val, str):
        # Try common formats
        for fmt in ('%Y-%m-%d', '%Y/%m/%d', '%d-%m-%Y', '%d/%m/%Y'):
            try:
                return datetime.strptime(val, fmt).date()
            except Exception:
                continue
    return None


def upgrade() -> None:
    bind = op.get_bind()

    # --- Backfill profile_dep_position from profile.dep_pos JSON ---
    try:
        result = bind.execute(text("SELECT id AS profile_id, dep_pos FROM profile WHERE dep_pos IS NOT NULL"))
    except Exception:
        result = []

    rows: list[dict[str, Any]] = []
    for r in result:
        profile_id = r["profile_id"] if isinstance(r, dict) else r.profile_id
        dep_pos = r["dep_pos"] if isinstance(r, dict) else r.dep_pos
        if not dep_pos or not isinstance(dep_pos, (list,)):
            continue
        for item in dep_pos:
            try:
                department_id = item.get('department_id') or item.get('dep_id')
                pos = item.get('position') or {}
                position_id = pos.get('pos_id') or pos.get('id')
                is_primary = item.get('is_primary')
                label = item.get('label')
                appointment_date = _parse_date(item.get('appointment_date'))
                expire_date = _parse_date(item.get('expire_date'))
                if department_id and position_id:
                    rows.append({
                        'profile_id': profile_id,
                        'department_id': department_id,
                        'position_id': position_id,
                        'is_primary': is_primary,
                        'label': label,
                        'appointment_date': appointment_date,
                        'expire_date': expire_date,
                    })
            except Exception:
                # Skip malformed item
                continue

    if rows:
        pdp_table = sa.table(
            'profile_dep_position',
            sa.column('profile_id', sa.Integer),
            sa.column('department_id', sa.Integer),
            sa.column('position_id', sa.Integer),
            sa.column('is_primary', sa.Boolean),
            sa.column('label', sa.String),
            sa.column('appointment_date', sa.Date),
            sa.column('expire_date', sa.Date),
        )
        # insert in batches
        batch_size = 1000
        for i in range(0, len(rows), batch_size):
            bind.execute(pdp_table.insert(), rows[i:i+batch_size])

    # --- Backfill collaborator_pen_name from collaborator.pen_name JSON ---
    try:
        result2 = bind.execute(text("SELECT id AS collaborator_id, pen_name FROM collaborator WHERE pen_name IS NOT NULL"))
    except Exception:
        result2 = []

    rows2: list[dict[str, Any]] = []
    for r in result2:
        collaborator_id = r["collaborator_id"] if isinstance(r, dict) else r.collaborator_id
        pen_name = r["pen_name"] if isinstance(r, dict) else r.pen_name
        if not pen_name or not isinstance(pen_name, (list,)):
            continue
        for name in pen_name:
            try:
                if isinstance(name, str) and name.strip():
                    rows2.append({
                        'collaborator_id': collaborator_id,
                        'name': name.strip(),
                    })
            except Exception:
                continue

    if rows2:
        cpn_table = sa.table(
            'collaborator_pen_name',
            sa.column('collaborator_id', sa.Integer),
            sa.column('name', sa.String),
        )
        batch_size = 1000
        for i in range(0, len(rows2), batch_size):
            # Use INSERT IGNORE semantics if available? Alembic doesn't expose it directly; rely on unique constraint to avoid duplicates via best-effort try/except.
            try:
                bind.execute(cpn_table.insert(), rows2[i:i+batch_size])
            except Exception:
                # Fallback to inserting individually when unique conflicts occur
                for row in rows2[i:i+batch_size]:
                    try:
                        bind.execute(cpn_table.insert(), row)
                    except Exception:
                        pass


def downgrade() -> None:
    # No data rollback for backfill
    pass
