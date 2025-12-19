"""create authorization tables

Revision ID: 2f4d9554ea5a
Revises: 85a23e68d836
Create Date: 2025-02-12 00:00:00.000000

"""
from __future__ import annotations

from typing import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = "2f4d9554ea5a"
down_revision = "85a23e68d836"
branch_labels: tuple[str, ...] | None = None
depends_on: tuple[str, ...] | None = None


def upgrade() -> None:
    op.create_table(
        "auth_roles",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(length=64), nullable=False, unique=True),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("level", sa.SmallInteger(), nullable=True),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("extra", mysql.JSON(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
        ),
        mysql_charset="utf8mb4",
        mysql_engine="InnoDB",
    )
    op.create_index(op.f("ix_auth_roles_code"), "auth_roles", ["code"], unique=True)

    op.create_table(
        "auth_permissions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("code", sa.String(length=128), nullable=False, unique=True),
        sa.Column("resource", sa.String(length=64), nullable=False),
        sa.Column("action", sa.String(length=64), nullable=False),
        sa.Column("scope", sa.String(length=64), nullable=True),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("extra", mysql.JSON(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
        ),
        mysql_charset="utf8mb4",
        mysql_engine="InnoDB",
    )
    op.create_index(
        op.f("ix_auth_permissions_code"),
        "auth_permissions",
        ["code"],
        unique=True,
    )

    op.create_table(
        "auth_role_permissions",
        sa.Column(
            "role_id",
            sa.Integer(),
            sa.ForeignKey("auth_roles.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "permission_id",
            sa.Integer(),
            sa.ForeignKey("auth_permissions.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint(
            "role_id", "permission_id", name="uq_auth_role_permission"
        ),
        mysql_charset="utf8mb4",
        mysql_engine="InnoDB",
    )

    op.create_table(
        "auth_profile_roles",
        sa.Column(
            "profile_id",
            sa.Integer(),
            sa.ForeignKey("profile.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "role_id",
            sa.Integer(),
            sa.ForeignKey("auth_roles.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("source", sa.String(length=64), nullable=True),
        sa.Column("extra", mysql.JSON(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
        ),
        sa.UniqueConstraint("profile_id", "role_id", name="uq_auth_profile_role"),
        mysql_charset="utf8mb4",
        mysql_engine="InnoDB",
    )

    roles_table = sa.table(
        "auth_roles",
        sa.column("code", sa.String(length=64)),
        sa.column("name", sa.String(length=128)),
        sa.column("level", sa.SmallInteger()),
        sa.column("description", sa.String(length=255)),
        sa.column("extra", mysql.JSON()),
    )

    permissions_table = sa.table(
        "auth_permissions",
        sa.column("code", sa.String(length=128)),
        sa.column("resource", sa.String(length=64)),
        sa.column("action", sa.String(length=64)),
        sa.column("scope", sa.String(length=64)),
        sa.column("description", sa.String(length=255)),
        sa.column("extra", mysql.JSON()),
    )

    roles_seed = [
        {
            "code": "ANYONE",
            "name": "Người đề xuất / Follower",
            "level": 10,
            "description": "Quyền mặc định cho mọi profile",
            "extra": None,
        },
        {
            "code": "TRUONG_PHONG",
            "name": "Trưởng phòng",
            "level": 20,
            "description": "Quản lý hồ sơ trong phòng ban phụ trách",
            "extra": None,
        },
        {
            "code": "TRINH_THI_LE",
            "name": "Ban Hành chính",
            "level": 30,
            "description": "Nghiệp vụ kiểm soát hồ sơ toàn hệ thống",
            "extra": None,
        },
        {
            "code": "BBT",
            "name": "Ban Biên tập",
            "level": 40,
            "description": "Duyệt và chỉnh sửa cuối cùng",
            "extra": None,
        },
        {
            "code": "XUAN_TOAN",
            "name": "Ban điều phối kỹ thuật",
            "level": 50,
            "description": "Xử lý xóa và hậu kiểm",
            "extra": None,
        },
        {
            "code": "SPECIAL",
            "name": "Secret Approver",
            "level": 60,
            "description": "Xử lý phê duyệt qua email đặc biệt",
            "extra": None,
        },
    ]

    op.bulk_insert(roles_table, roles_seed)

    permissions_seed = [
        {
            "code": "collaborator.view.self_follow",
            "resource": "collaborator",
            "action": "view",
            "scope": "self_follow",
            "description": "Xem hồ sơ do mình đề xuất hoặc đang theo dõi",
            "extra": None,
        },
        {
            "code": "collaborator.view.department",
            "resource": "collaborator",
            "action": "view",
            "scope": "department",
            "description": "Xem hồ sơ trong phòng ban quản lý",
            "extra": None,
        },
        {
            "code": "collaborator.view.all",
            "resource": "collaborator",
            "action": "view",
            "scope": "all",
            "description": "Xem mọi hồ sơ",
            "extra": None,
        },
        {
            "code": "collaborator.create",
            "resource": "collaborator",
            "action": "create",
            "scope": None,
            "description": "Tạo đề xuất cộng tác viên",
            "extra": None,
        },
        {
            "code": "collaborator.update.draft_self",
            "resource": "collaborator",
            "action": "update",
            "scope": "draft_self",
            "description": "Chỉnh sửa hồ sơ draft của chính mình",
            "extra": None,
        },
        {
            "code": "collaborator.update.draft_department",
            "resource": "collaborator",
            "action": "update",
            "scope": "draft_department",
            "description": "Chỉnh sửa hồ sơ draft trong phòng ban",
            "extra": None,
        },
        {
            "code": "collaborator.update.all",
            "resource": "collaborator",
            "action": "update",
            "scope": "all",
            "description": "Chỉnh sửa mọi hồ sơ",
            "extra": None,
        },
        {
            "code": "collaborator.reupdate.request",
            "resource": "collaborator",
            "action": "request_reupdate",
            "scope": None,
            "description": "Gửi yêu cầu cập nhật lại hồ sơ",
            "extra": None,
        },
        {
            "code": "workflow.approve.step_truong_phong",
            "resource": "workflow",
            "action": "approve",
            "scope": "truong_phong",
            "description": "Duyệt ở bước Trưởng phòng",
            "extra": None,
        },
        {
            "code": "workflow.approve.step_trinh_thi_le",
            "resource": "workflow",
            "action": "approve",
            "scope": "trinh_thi_le",
            "description": "Duyệt ở bước Ban hành chính",
            "extra": None,
        },
        {
            "code": "workflow.approve.step_bbt",
            "resource": "workflow",
            "action": "approve",
            "scope": "bbt",
            "description": "Duyệt ở bước Ban biên tập",
            "extra": None,
        },
        {
            "code": "workflow.reject.step_truong_phong",
            "resource": "workflow",
            "action": "reject",
            "scope": "truong_phong",
            "description": "Từ chối ở bước Trưởng phòng",
            "extra": None,
        },
        {
            "code": "workflow.reject.step_trinh_thi_le",
            "resource": "workflow",
            "action": "reject",
            "scope": "trinh_thi_le",
            "description": "Từ chối ở bước Ban hành chính",
            "extra": None,
        },
        {
            "code": "workflow.reject.step_bbt",
            "resource": "workflow",
            "action": "reject",
            "scope": "bbt",
            "description": "Từ chối ở bước Ban biên tập",
            "extra": None,
        },
        {
            "code": "collaborator.delete.request",
            "resource": "collaborator",
            "action": "delete",
            "scope": "request",
            "description": "Gửi yêu cầu ngừng hợp tác",
            "extra": None,
        },
        {
            "code": "workflow.approve_delete.step_truong_phong",
            "resource": "workflow",
            "action": "approve_delete",
            "scope": "truong_phong",
            "description": "Duyệt yêu cầu xóa ở bước Trưởng phòng",
            "extra": None,
        },
        {
            "code": "workflow.approve_delete.step_trinh_thi_le",
            "resource": "workflow",
            "action": "approve_delete",
            "scope": "trinh_thi_le",
            "description": "Duyệt yêu cầu xóa ở bước Ban hành chính",
            "extra": None,
        },
        {
            "code": "workflow.approve_delete.step_bbt",
            "resource": "workflow",
            "action": "approve_delete",
            "scope": "bbt",
            "description": "Duyệt yêu cầu xóa ở bước Ban biên tập",
            "extra": None,
        },
        {
            "code": "collaborator.delete.execute_any",
            "resource": "collaborator",
            "action": "delete",
            "scope": "execute_any",
            "description": "Xóa trực tiếp hồ sơ",
            "extra": None,
        },
        {
            "code": "collaborator.state.deactivate",
            "resource": "collaborator",
            "action": "deactivate",
            "scope": "all",
            "description": "Vô hiệu hóa cộng tác viên",
            "extra": None,
        },
        {
            "code": "collaborator.state.activate",
            "resource": "collaborator",
            "action": "activate",
            "scope": "all",
            "description": "Kích hoạt lại cộng tác viên",
            "extra": None,
        },
        {
            "code": "workflow.secret.approve",
            "resource": "workflow",
            "action": "approve",
            "scope": "secret",
            "description": "Duyệt qua email secret",
            "extra": None,
        },
        {
            "code": "workflow.secret.reject",
            "resource": "workflow",
            "action": "reject",
            "scope": "secret",
            "description": "Từ chối qua email secret",
            "extra": None,
        },
        {
            "code": "workflow.secret.approve_delete",
            "resource": "workflow",
            "action": "approve_delete",
            "scope": "secret",
            "description": "Duyệt yêu cầu xóa qua email secret",
            "extra": None,
        },
    ]

    op.bulk_insert(permissions_table, permissions_seed)

    bind = op.get_bind()

    roles_lookup = sa.table(
        "auth_roles",
        sa.column("id", sa.Integer()),
        sa.column("code", sa.String(length=64)),
    )
    permissions_lookup = sa.table(
        "auth_permissions",
        sa.column("id", sa.Integer()),
        sa.column("code", sa.String(length=128)),
    )

    role_rows = bind.execute(
        sa.select(roles_lookup.c.id, roles_lookup.c.code)
    ).fetchall()
    permission_rows = bind.execute(
        sa.select(permissions_lookup.c.id, permissions_lookup.c.code)
    ).fetchall()

    role_map = {row.code: row.id for row in role_rows}
    permission_map = {row.code: row.id for row in permission_rows}

    def map_pairs(role_code: str, permission_codes: Sequence[str]) -> list[dict[str, int]]:
        role_id = role_map[role_code]
        return [
            {
                "role_id": role_id,
                "permission_id": permission_map[permission_code],
            }
            for permission_code in permission_codes
        ]

    role_permission_pairs: list[dict[str, int]] = []
    role_permission_pairs.extend(
        map_pairs(
            "ANYONE",
            [
                "collaborator.create",
                "collaborator.view.self_follow",
                "collaborator.update.draft_self",
                "collaborator.reupdate.request",
                "collaborator.delete.request",
            ],
        )
    )
    role_permission_pairs.extend(
        map_pairs(
            "TRUONG_PHONG",
            [
                "collaborator.create",
                "collaborator.view.department",
                "collaborator.update.draft_department",
                "collaborator.reupdate.request",
                "workflow.approve.step_truong_phong",
                "workflow.reject.step_truong_phong",
                "collaborator.delete.request",
                "workflow.approve_delete.step_truong_phong",
            ],
        )
    )
    role_permission_pairs.extend(
        map_pairs(
            "TRINH_THI_LE",
            [
                "collaborator.create",
                "collaborator.view.all",
                "collaborator.update.all",
                "workflow.approve.step_trinh_thi_le",
                "workflow.reject.step_trinh_thi_le",
                "collaborator.delete.execute_any",
                "workflow.approve_delete.step_trinh_thi_le",
                "collaborator.state.deactivate",
                "collaborator.state.activate",
            ],
        )
    )
    role_permission_pairs.extend(
        map_pairs(
            "BBT",
            [
                "collaborator.view.all",
                "collaborator.update.all",
                "workflow.approve.step_bbt",
                "workflow.reject.step_bbt",
                "collaborator.delete.execute_any",
                "workflow.approve_delete.step_bbt",
            ],
        )
    )
    role_permission_pairs.extend(
        map_pairs(
            "XUAN_TOAN",
            [
                "collaborator.view.all",
                "collaborator.update.all",
                "collaborator.delete.execute_any",
            ],
        )
    )
    role_permission_pairs.extend(
        map_pairs(
            "SPECIAL",
            [
                "workflow.secret.approve",
                "workflow.secret.reject",
                "workflow.secret.approve_delete",
            ],
        )
    )

    role_permissions_table = sa.table(
        "auth_role_permissions",
        sa.column("role_id", sa.Integer()),
        sa.column("permission_id", sa.Integer()),
    )
    op.bulk_insert(role_permissions_table, role_permission_pairs)

    # Gán role ANYONE cho toàn bộ profile hiện hữu để bảo toàn hành vi cũ
    anyone_role_id = role_map.get("ANYONE")
    if anyone_role_id:
        bind.execute(
            sa.text(
                "INSERT INTO auth_profile_roles (profile_id, role_id, source) "
                "SELECT id, :role_id, :source FROM profile"
            ),
            {"role_id": anyone_role_id, "source": "seed:default"},
        )


def downgrade() -> None:
    op.drop_table("auth_profile_roles")
    op.drop_table("auth_role_permissions")
    op.drop_index(op.f("ix_auth_permissions_code"), table_name="auth_permissions")
    op.drop_table("auth_permissions")
    op.drop_index(op.f("ix_auth_roles_code"), table_name="auth_roles")
    op.drop_table("auth_roles")
