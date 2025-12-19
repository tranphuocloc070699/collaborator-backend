"""seed_profile_roles_for_specific_users

Revision ID: 9ca58800795b
Revises: 2f4d9554ea5a
Create Date: 2025-09-24 12:32:56.281556

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '9ca58800795b'
down_revision = '2f4d9554ea5a'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Seed profile_roles cho các user cụ thể để thay thế hard-code full_name trong factory.py"""
    
    bind = op.get_bind()
    
    # Lookup tables
    roles_lookup = sa.table(
        "auth_roles",
        sa.column("id", sa.Integer()),
        sa.column("code", sa.String(length=64)),
    )
    
    # Get role IDs
    role_rows = bind.execute(
        sa.select(roles_lookup.c.id, roles_lookup.c.code)
    ).fetchall()
    role_map = {row.code: row.id for row in role_rows}
    
    # Mapping user full_name -> roles (theo factory.py hiện tại)
    user_role_mappings = [
        # TRỊNH THỊ LỆ -> TRINH_THI_LE role
        {
            "full_name": "TRỊNH THỊ LỆ",
            "roles": ["TRINH_THI_LE"],
            "source": "seed:specific_user"
        },
        # PHAN NGHỆ ĐÔ -> TRUONG_PHONG role  
        {
            "full_name": "PHAN NGHỆ ĐÔ", 
            "roles": ["TRUONG_PHONG"],
            "source": "seed:specific_user"
        },
        # ĐINH MINH TRUNG -> BBT role
        {
            "full_name": "ĐINH MINH TRUNG",
            "roles": ["BBT"], 
            "source": "seed:specific_user"
        },
        # TRẦN XUÂN TOÀN -> XUAN_TOAN role
        {
            "full_name": "TRẦN XUÂN TOÀN",
            "roles": ["XUAN_TOAN"],
            "source": "seed:specific_user"
        },
        # PHẠM ANH PHI -> XUAN_TOAN role
        {
            "full_name": "PHẠM ANH PHI", 
            "roles": ["XUAN_TOAN"],
            "source": "seed:specific_user"
        },
        # NGUYỄN HOÀI NAM -> XUAN_TOAN role
        {
            "full_name": "NGUYỄN HOÀI NAM",
            "roles": ["XUAN_TOAN"], 
            "source": "seed:specific_user"
        },
        # NGUYỄN THANH NHÃ -> XUAN_TOAN role
        {
            "full_name": "NGUYỄN THANH NHÃ",
            "roles": ["XUAN_TOAN"],
            "source": "seed:specific_user"
        },
        # Nguyễn Thị Thanh Kiều -> XUAN_TOAN role
        {
            "full_name": "Nguyễn Thị Thanh Kiều",
            "roles": ["XUAN_TOAN"],
            "source": "seed:specific_user"
        },
        # NGUYỄN VĂN LỢI -> ANYONE role (đã có từ seed mặc định, chỉ để tham khảo)
        {
            "full_name": "NGUYỄN VĂN LỢI",
            "roles": ["ANYONE"],
            "source": "seed:specific_user"
        },
    ]
    
    # Seed profile_roles
    profile_roles_to_insert = []
    
    for mapping in user_role_mappings:
        full_name = mapping["full_name"]
        roles = mapping["roles"]
        source = mapping["source"]
        
        # Tìm profile theo full_name
        profile_result = bind.execute(
            sa.text("SELECT id FROM profile WHERE full_name = :full_name"),
            {"full_name": full_name}
        ).fetchone()
        
        if profile_result:
            profile_id = profile_result[0]
            
            for role_code in roles:
                role_id = role_map.get(role_code)
                if role_id:
                    # Kiểm tra xem đã tồn tại chưa
                    existing = bind.execute(
                        sa.text(
                            "SELECT 1 FROM auth_profile_roles WHERE profile_id = :profile_id AND role_id = :role_id"
                        ),
                        {"profile_id": profile_id, "role_id": role_id}
                    ).fetchone()
                    
                    if not existing:
                        profile_roles_to_insert.append({
                            "profile_id": profile_id,
                            "role_id": role_id,
                            "source": source
                        })
    
    # Insert profile_roles
    if profile_roles_to_insert:
        profile_roles_table = sa.table(
            "auth_profile_roles",
            sa.column("profile_id", sa.Integer()),
            sa.column("role_id", sa.Integer()),
            sa.column("source", sa.String(length=64)),
        )
        op.bulk_insert(profile_roles_table, profile_roles_to_insert)


def downgrade() -> None:
    """Xóa các profile_roles được seed bởi migration này"""
    bind = op.get_bind()
    
    # Xóa các profile_roles có source = 'seed:specific_user'
    bind.execute(
        sa.text("DELETE FROM auth_profile_roles WHERE source = 'seed:specific_user'")
    )
