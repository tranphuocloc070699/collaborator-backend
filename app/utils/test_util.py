import uuid
from enum import Enum
from typing import Any, Dict, Iterable, List, Optional

import jwt
from fastapi import Request

from app.modules.authorization.application.schemas import (
    PermissionDTO,
    RoleContext,
    UserPermissionContext,
)
from app.modules.collaborator_type.domain.models import CollaboratorType
from app.modules.department.domain.models import Department
from app.modules.profile.domain.models import Profile


# ==================== COLLABORATOR PROJECT USERS ====================
class UserToken(str, Enum):
    """JWT Tokens for test users in collaborator project"""

    # Test users from test_wk_collaborator.py and test_collaborator.py
    LOI = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6Mzc3LCJleHAiOjIyNzc1MDkzMjN9.NK3x8KPauQWqiSWhOtua3c8KpO8uTBJIp8hm2lpBMFI"
    DO = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MjU5LCJleHAiOjE3NjY1MjQ4ODF9.zdox34s_bYhV6tPbHXuUJNquvOwi3z4aDljWaojjp44"
    LE = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6MjQyLCJleHAiOjE3NjY1MzYyODN9.ms2iY5n42cyWskNcOoHmpe47Md0NeoGSu__jfo0et2U"
    MINH_TRUNG = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6NCwiZXhwIjoxNzY2NTI1MTMzfQ.dBmqg7RRpw7DhLqe_uaFF6oiwbMJdvYkN5ZaaIh209I"
    TOAN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6NywiZXhwIjoxNzY2NTI1MTMzfQ.example_token_for_toan"

    # Special tokens for testing authentication scenarios
    USER_NO_PERMISSION = "invalid_no_permission_token"
    INVALID_TOKEN = "invalid_token_for_testing"
    EXPIRED_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6OTk5LCJleHAiOjE2MDAwMDAwMDB9.invalid_signature"
    MALFORMED_TOKEN = "malformed.token.structure"


class ProfileIdEnum(int, Enum):
    """Profile IDs for test users in collaborator project"""

    # Profile IDs from test files
    LOI = 361  # NGUYỄN VĂN LỢI (CNTT)
    DO = 36  # PHAN NGHỆ ĐÔ
    LE = 50  # TRỊNH THỊ LỆ
    MINH_TRUNG = 6  # ĐINH MINH TRUNG
    TOAN = 7  # TRẦN XUÂN TOÀN


class UserIdEnum(int, Enum):
    """User IDs for test users in collaborator project"""

    # User IDs from test files
    LOI = 377  # NGUYỄN VĂN LỢI (CNTT)
    DO = 259  # PHAN NGHỆ ĐÔ
    LE = 242  # TRỊNH THỊ LỆ
    MINH_TRUNG = 4  # ĐINH MINH TRUNG
    TOAN = 7  # TRẦN XUÂN TOÀN

    # Special user IDs for testing authentication scenarios
    USER_NO_PERMISSION = 999  # User without permissions
    INVALID_USER = 998  # Invalid user for testing


def setup_dynamic_auth_override(main_app: Any) -> None:
    """Setup dynamic authentication override for testing

    Args:
        main_app: FastAPI application instance
    """
    from cores.interface.index import CheckPermissionResult
    from cores.middleware.auth import check_permission_middleware

    async def dynamic_check_permission_override(req: Request) -> None:
        user_id = int(req.headers.get("user-id", "1"))
        req.state.requester = CheckPermissionResult(can_action=True, user_id=user_id)

    main_app.dependency_overrides[check_permission_middleware] = (
        dynamic_check_permission_override
    )


def get_profile_mapping() -> dict[str, int]:
    """Get mapping of user names to profile IDs for easy access in tests

    Returns:
        Dict mapping user names to profile IDs
    """
    return {
        "le": ProfileIdEnum.LE.value,
        "loi": ProfileIdEnum.LOI.value,
        "do": ProfileIdEnum.DO.value,
        "minhtrung": ProfileIdEnum.MINH_TRUNG.value,
        "toan": ProfileIdEnum.TOAN.value,
    }


def get_profile_data_mapping() -> dict[str, Profile]:
    """Get mapping of user names to profile data for easy access in tests

    Returns:
        Dict mapping user names to profile data
    """
    return {
        "le": Profile(
            id=ProfileIdEnum.LE.value,
            user_id=UserIdEnum.LE.value,
            full_name="TRỊNH THỊ LỆ",
            gender=0,  # Femail,
            dep_pos=[
                {
                    "id": 2646,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 29,
                        "pos_name": "Phó Trưởng ban",
                        "identifier": "TPPB",
                        "pos_type_id": 1,
                        "pos_management_id": 201,
                    },
                    "department": {
                        "id": 10,
                        "name": "Phòng Tổ chức - Hành chính",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:46",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T06:15:26",
                    },
                    "department_id": 10,
                    "user_full_name": "TRỊNH THỊ LỆ",
                    "department_name": "Phòng Tổ chức - Hành chính",
                    "position_management": {
                        "id": 201,
                        "level": None,
                        "pos_id": 29,
                        "position": {"id": 29, "name": "Phó Trưởng ban"},
                        "created_at": "2024-03-19T05:07:25",
                        "deleted_at": None,
                        "updated_at": "2025-03-19T06:04:41",
                        "pos_type_id": 1,
                        "position_type": {"id": 1, "identifier": "default"},
                    },
                },
                {
                    "id": 2647,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 16,
                        "pos_name": "Ủy viên",
                        "identifier": "default",
                        "pos_type_id": 1,
                        "pos_management_id": 17,
                    },
                    "department": {
                        "id": 44,
                        "name": "Ban Thanh tra nhân dân",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:35",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:40:35",
                    },
                    "department_id": 44,
                    "user_full_name": "TRỊNH THỊ LỆ",
                    "department_name": "Ban Thanh tra nhân dân",
                    "position_management": {
                        "id": 17,
                        "level": None,
                        "pos_id": 16,
                        "position": {"id": 16, "name": "Ủy viên"},
                        "created_at": "2023-12-06T08:39:48",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:39:48",
                        "pos_type_id": 1,
                        "position_type": {"id": 1, "identifier": "default"},
                    },
                },
            ],
            pro_dep_pos=[
                {
                    "id": 90,
                    "label": None,
                    "position": {"id": 16, "name": "Ủy viên"},
                    "expertise": {"id": 5, "name": "Chi hội Nhà báo"},
                    "department": {
                        "id": 44,
                        "name": "Ban Thanh tra nhân dân",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:35",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:40:35",
                    },
                },
                {
                    "id": 2500,
                    "label": None,
                    "position": {"id": 29, "name": "Phó Trưởng ban"},
                    "expertise": None,
                    "department": {
                        "id": 10,
                        "name": "Ban Tổ chức hành chính",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:46",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T06:15:26",
                    },
                },
            ],
        ),
        "loi": Profile(
            id=ProfileIdEnum.LOI.value,
            user_id=UserIdEnum.LOI.value,
            full_name="NGUYỄN VĂN LỢI",
            gender=1,  # Male,
            dep_pos=[
                {
                    "id": 843,
                    "label": "",
                    "parent": {
                        "id": 29,
                        "name": "Ban Công nghệ Thông tin",
                        "note": None,
                        "phone": "0999999999",
                        "parent": None,
                        "address": "Lầu 1",
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:21",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T03:52:58",
                    },
                    "position": {
                        "level": None,
                        "pos_id": 35,
                        "pos_name": "Tổ trưởng",
                        "identifier": "TT",
                        "pos_type_id": 15,
                        "pos_management_id": 40,
                    },
                    "department": {
                        "id": 97,
                        "name": "Tổ Backend",
                        "note": None,
                        "phone": None,
                        "parent": {
                            "id": 29,
                            "name": "Ban Công nghệ Thông tin",
                            "note": None,
                            "phone": "0999999999",
                            "parent": None,
                            "address": "Lầu 1",
                            "parent_id": None,
                            "created_at": "2023-12-06T08:40:21",
                            "deleted_at": None,
                            "manager_id": None,
                            "updated_at": "2025-03-19T03:52:58",
                        },
                        "address": None,
                        "parent_id": 29,
                        "created_at": "2023-12-06T08:46:15",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:46:15",
                    },
                    "department_id": 97,
                    "user_full_name": "NGUYỄN VĂN LỢI (CNTT)",
                    "department_name": "Tổ Backend",
                    "position_management": {
                        "id": 40,
                        "level": None,
                        "pos_id": 35,
                        "position": {"id": 35, "name": "Tổ trưởng"},
                        "created_at": "2023-12-06T08:40:52",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:40:52",
                        "pos_type_id": 15,
                        "position_type": {"id": 15, "identifier": "TT"},
                    },
                },
                {
                    "id": 844,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 36,
                        "pos_name": "Tổ trưởng Công đoàn",
                        "identifier": "TT",
                        "pos_type_id": 15,
                        "pos_management_id": 53,
                    },
                    "department": {
                        "id": 29,
                        "name": "Ban Công nghệ Thông tin",
                        "note": None,
                        "phone": "0999999999",
                        "parent": None,
                        "address": "Lầu 1",
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:21",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T03:52:58",
                    },
                    "department_id": 29,
                    "user_full_name": "NGUYỄN VĂN LỢI (CNTT)",
                    "department_name": "Ban Công nghệ Thông tin",
                    "position_management": {
                        "id": 53,
                        "level": None,
                        "pos_id": 36,
                        "position": {"id": 36, "name": "Tổ trưởng Công đoàn"},
                        "created_at": "2023-12-06T08:41:41",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:41:41",
                        "pos_type_id": 15,
                        "position_type": {"id": 15, "identifier": "TT"},
                    },
                },
                {
                    "id": 1882,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 86,
                        "pos_name": "Phó Bí thư chi đoàn",
                        "identifier": "PBTCĐ",
                        "pos_type_id": 26,
                        "pos_management_id": 108,
                    },
                    "department": {
                        "id": 84,
                        "name": "Chi đoàn Tòa soạn",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:43:19",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:43:19",
                    },
                    "department_id": 84,
                    "user_full_name": "NGUYỄN VĂN LỢI (CNTT)",
                    "department_name": "Chi đoàn Tòa soạn",
                    "position_management": {
                        "id": 108,
                        "level": None,
                        "pos_id": 86,
                        "position": {"id": 86, "name": "Phó Bí thư chi đoàn"},
                        "created_at": "2023-12-06T08:44:14",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:44:14",
                        "pos_type_id": 26,
                        "position_type": {"id": 26, "identifier": "PBTCĐ"},
                    },
                },
            ],
            pro_dep_pos=[
                {
                    "id": 504,
                    "label": "",
                    "position": {"id": 35, "name": "Tổ trưởng"},
                    "expertise": None,
                    "department": {
                        "id": 97,
                        "name": "Tổ Backend",
                        "note": None,
                        "phone": None,
                        "parent": {
                            "id": 29,
                            "name": "Ban Công nghệ Thông tin",
                            "note": None,
                            "phone": "0999999999",
                            "parent": None,
                            "address": "Lầu 1",
                            "parent_id": None,
                            "created_at": "2023-12-06T08:40:21",
                            "deleted_at": None,
                            "manager_id": None,
                            "updated_at": "2025-03-19T03:52:58",
                        },
                        "address": None,
                        "parent_id": 29,
                        "created_at": "2023-12-06T08:46:15",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:46:15",
                    },
                },
                {
                    "id": 505,
                    "label": "",
                    "position": {"id": 35, "name": "Tổ trưởng"},
                    "expertise": {"id": 8, "name": "Công đoàn"},
                    "department": {
                        "id": 29,
                        "name": "Ban Công nghệ Thông tin",
                        "note": None,
                        "phone": "0999999999",
                        "parent": None,
                        "address": "Lầu 1",
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:21",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T03:52:58",
                    },
                },
                {
                    "id": 1378,
                    "label": "",
                    "position": {"id": 172, "name": "Phó Bí Thư"},
                    "expertise": {"id": 29, "name": "Chi đoàn"},
                    "department": {
                        "id": 84,
                        "name": "Chi đoàn Tòa soạn",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:43:19",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:43:19",
                    },
                },
            ],
        ),
        "do": Profile(
            id=ProfileIdEnum.DO.value,
            user_id=UserIdEnum.DO.value,
            full_name="PHAN NGHỆ ĐÔ",
            gender=1,  # Male,
            dep_pos=[
                {
                    "id": 2637,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 21,
                        "pos_name": "Trưởng ban",
                        "identifier": "default",
                        "pos_type_id": 1,
                        "pos_management_id": 206,
                    },
                    "department": {
                        "id": 29,
                        "name": "Ban Công nghệ Thông tin",
                        "note": None,
                        "phone": "0999999999",
                        "parent": None,
                        "address": "Lầu 1",
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:21",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T03:52:58",
                    },
                    "department_id": 29,
                    "user_full_name": "PHAN NGHỆ ĐÔ",
                    "department_name": "Ban Công nghệ Thông tin",
                    "position_management": {
                        "id": 206,
                        "level": None,
                        "pos_id": 21,
                        "position": {"id": 21, "name": "Trưởng ban"},
                        "created_at": "2024-03-19T05:07:31",
                        "deleted_at": None,
                        "updated_at": "2024-03-19T05:07:31",
                        "pos_type_id": 1,
                        "position_type": {"id": 1, "identifier": "default"},
                    },
                }
            ],
            pro_dep_pos=[
                {
                    "id": 2533,
                    "label": None,
                    "position": {"id": 21, "name": "Trưởng ban"},
                    "expertise": None,
                    "department": {
                        "id": 29,
                        "name": "Ban Công nghệ Thông tin",
                        "note": None,
                        "phone": "0999999999",
                        "parent": None,
                        "address": "Lầu 1",
                        "parent_id": None,
                        "created_at": "2023-12-06T08:40:21",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2025-03-19T03:52:58",
                    },
                }
            ],
        ),
        "minhtrung": Profile(
            id=ProfileIdEnum.MINH_TRUNG.value,
            user_id=UserIdEnum.MINH_TRUNG.value,
            full_name="ĐINH MINH TRUNG",
            gender=1,  # Male,
            dep_pos=[
                {
                    "id": 14,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 8,
                        "pos_name": "Bí thư Đảng ủy",
                        "identifier": "BTĐU",
                        "pos_type_id": 8,
                        "pos_management_id": 9,
                    },
                    "department": {
                        "id": 4,
                        "name": "Đảng bộ Bộ phận Báo Tuổi Trẻ",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                    "department_id": 4,
                    "user_full_name": "ĐINH MINH TRUNG",
                    "department_name": "Đảng bộ Bộ phận Báo Tuổi Trẻ",
                    "position_management": {
                        "id": 9,
                        "level": None,
                        "pos_id": 8,
                        "position": {"id": 8, "name": "Bí thư Đảng ủy"},
                        "created_at": "2023-12-06T08:39:41",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:39:41",
                        "pos_type_id": 8,
                        "position_type": {"id": 8, "identifier": "BTĐU"},
                    },
                },
                {
                    "id": 15,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 7,
                        "pos_name": "Phó Tổng Biên tập",
                        "identifier": "BBT",
                        "pos_type_id": 6,
                        "pos_management_id": 8,
                    },
                    "department": {
                        "id": 5,
                        "name": "Ban Biên tập",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                    "department_id": 5,
                    "user_full_name": "ĐINH MINH TRUNG",
                    "department_name": "Ban Biên tập",
                    "position_management": {
                        "id": 8,
                        "level": None,
                        "pos_id": 7,
                        "position": {"id": 7, "name": "Phó Tổng Biên tập"},
                        "created_at": "2023-12-06T08:39:40",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:39:40",
                        "pos_type_id": 6,
                        "position_type": {"id": 6, "identifier": "BBT"},
                    },
                },
            ],
            pro_dep_pos=[
                {
                    "id": 10,
                    "label": "",
                    "position": {"id": 170, "name": "Bí thư"},
                    "expertise": {"id": 3, "name": "Đảng ủy"},
                    "department": {
                        "id": 4,
                        "name": "Đảng bộ Bộ phận Báo Tuổi Trẻ",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                },
                {
                    "id": 11,
                    "label": "",
                    "position": {"id": 7, "name": "Phó Tổng Biên tập"},
                    "expertise": None,
                    "department": {
                        "id": 5,
                        "name": "Ban Biên tập",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                },
            ],
        ),
        "toan": Profile(
            id=ProfileIdEnum.TOAN.value,
            user_id=UserIdEnum.TOAN.value,
            full_name="TRẦN XUÂN TOÀN",
            gender=1,  # Male,
            dep_pos=[
                {
                    "id": 17,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 4,
                        "pos_name": "Đảng ủy viên",
                        "identifier": "ĐUV",
                        "pos_type_id": 5,
                        "pos_management_id": 5,
                    },
                    "department": {
                        "id": 4,
                        "name": "Đảng bộ Bộ phận Báo Tuổi Trẻ",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                    "department_id": 4,
                    "user_full_name": "TRẦN XUÂN TOÀN",
                    "department_name": "Đảng bộ Bộ phận Báo Tuổi Trẻ",
                    "position_management": {
                        "id": 5,
                        "level": None,
                        "pos_id": 4,
                        "position": {"id": 4, "name": "Đảng ủy viên"},
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:39:39",
                        "pos_type_id": 5,
                        "position_type": {"id": 5, "identifier": "ĐUV"},
                    },
                },
                {
                    "id": 19,
                    "label": "",
                    "parent": None,
                    "position": {
                        "level": None,
                        "pos_id": 7,
                        "pos_name": "Phó Tổng Biên tập",
                        "identifier": "BBT",
                        "pos_type_id": 6,
                        "pos_management_id": 8,
                    },
                    "department": {
                        "id": 5,
                        "name": "Ban Biên tập",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                    "department_id": 5,
                    "user_full_name": "TRẦN XUÂN TOÀN",
                    "department_name": "Ban Biên tập",
                    "position_management": {
                        "id": 8,
                        "level": None,
                        "pos_id": 7,
                        "position": {"id": 7, "name": "Phó Tổng Biên tập"},
                        "created_at": "2023-12-06T08:39:40",
                        "deleted_at": None,
                        "updated_at": "2023-12-06T08:39:40",
                        "pos_type_id": 6,
                        "position_type": {"id": 6, "identifier": "BBT"},
                    },
                },
            ],
            pro_dep_pos=[
                {
                    "id": 12,
                    "label": None,
                    "position": {"id": 4, "name": "Đảng ủy viên"},
                    "expertise": {"id": 1, "name": "Đảng bộ Bộ phận"},
                    "department": {
                        "id": 4,
                        "name": "Đảng bộ Bộ phận Báo Tuổi Trẻ",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                },
                {
                    "id": 14,
                    "label": None,
                    "position": {"id": 7, "name": "Phó Tổng Biên tập"},
                    "expertise": None,
                    "department": {
                        "id": 5,
                        "name": "Ban Biên tập",
                        "note": None,
                        "phone": None,
                        "parent": None,
                        "address": None,
                        "parent_id": None,
                        "created_at": "2023-12-06T08:39:39",
                        "deleted_at": None,
                        "manager_id": None,
                        "updated_at": "2023-12-06T08:39:39",
                    },
                },
            ],
        ),
    }


def get_user_mapping() -> dict[str, int]:
    """Get mapping of user names to user IDs for easy access in tests

    Based on RoleEnum mapping:
    - loi: ROLE_ANYONE (NGUYỄN VĂN LỢI)
    - le: ROLE_TRINH_THI_LE (TRỊNH THỊ LỆ)
    - do: ROLE_TRUONG_PHONG (PHAN NGHỆ ĐÔ)
    - minhtrung: ROLE_BBT (ĐINH MINH TRUNG)
    - toan: ROLE_XUAN_TOAN (TRẦN XUÂN TOÀN)

    Returns:
        Dict mapping user names to user IDs
    """
    return {
        "le": UserIdEnum.LE.value,  # 242 - TRỊNH THỊ LỆ (ROLE_TRINH_THI_LE)
        "loi": UserIdEnum.LOI.value,  # 377 - NGUYỄN VĂN LỢI (ROLE_ANYONE)
        "do": UserIdEnum.DO.value,  # 259 - PHAN NGHỆ ĐÔ (ROLE_TRUONG_PHONG)
        "minhtrung": UserIdEnum.MINH_TRUNG.value,  # 4 - ĐINH MINH TRUNG (ROLE_BBT)
        "toan": UserIdEnum.TOAN.value,  # 7 - TRẦN XUÂN TOÀN (ROLE_XUAN_TOAN)
    }


def get_token_mapping() -> dict[str, str]:
    """Get mapping of user names to JWT tokens for easy access in tests

    Returns:
        Dict mapping user names to JWT tokens
    """
    return {
        "le": UserToken.LE.value,
        "loi": UserToken.LOI.value,
        "do": UserToken.DO.value,
        "minhtrung": UserToken.MINH_TRUNG.value,
        "toan": UserToken.TOAN.value,
    }


# -----------------------------------------------------------------------------
# RBAC test scaffolding helpers
# -----------------------------------------------------------------------------

ROLE_CATALOG: Dict[str, Dict[str, Any]] = {
    "ANYONE": {
        "name": "Người đề xuất / Follower",
        "level": 10,
        "description": "Quyền mặc định cho mọi profile",
    },
    "TRUONG_PHONG": {
        "name": "Trưởng phòng",
        "level": 20,
        "description": "Quản lý hồ sơ trong phòng ban phụ trách",
    },
    "TRINH_THI_LE": {
        "name": "Ban Hành chính",
        "level": 30,
        "description": "Nghiệp vụ kiểm soát hồ sơ toàn hệ thống",
    },
    "BBT": {
        "name": "Ban Biên tập",
        "level": 40,
        "description": "Duyệt và chỉnh sửa cuối cùng",
    },
    "XUAN_TOAN": {
        "name": "Ban điều phối kỹ thuật",
        "level": 50,
        "description": "Xử lý xóa và hậu kiểm",
    },
    "SPECIAL": {
        "name": "Secret Approver",
        "level": 60,
        "description": "Xử lý phê duyệt qua email đặc biệt",
    },
}

PERMISSION_CATALOG: Dict[str, Dict[str, Any]] = {
    "collaborator.create": {
        "resource": "collaborator",
        "action": "create",
        "scope": None,
        "description": "Tạo đề xuất cộng tác viên",
    },
    "collaborator.view.self_follow": {
        "resource": "collaborator",
        "action": "view",
        "scope": "self_follow",
        "description": "Xem hồ sơ do mình đề xuất hoặc đang theo dõi",
    },
    "collaborator.view.department": {
        "resource": "collaborator",
        "action": "view",
        "scope": "department",
        "description": "Xem hồ sơ trong phòng ban quản lý",
    },
    "collaborator.view.all": {
        "resource": "collaborator",
        "action": "view",
        "scope": "all",
        "description": "Xem mọi hồ sơ",
    },
    "collaborator.update.draft_self": {
        "resource": "collaborator",
        "action": "update",
        "scope": "draft_self",
        "description": "Chỉnh sửa hồ sơ draft của chính mình",
    },
    "collaborator.update.draft_department": {
        "resource": "collaborator",
        "action": "update",
        "scope": "draft_department",
        "description": "Chỉnh sửa hồ sơ draft trong phòng ban",
    },
    "collaborator.update.all": {
        "resource": "collaborator",
        "action": "update",
        "scope": "all",
        "description": "Chỉnh sửa mọi hồ sơ",
    },
    "collaborator.reupdate.request": {
        "resource": "collaborator",
        "action": "request_reupdate",
        "scope": None,
        "description": "Gửi yêu cầu cập nhật lại hồ sơ",
    },
    "workflow.approve.step_truong_phong": {
        "resource": "workflow",
        "action": "approve",
        "scope": "truong_phong",
        "description": "Duyệt ở bước Trưởng phòng",
    },
    "workflow.approve.step_trinh_thi_le": {
        "resource": "workflow",
        "action": "approve",
        "scope": "trinh_thi_le",
        "description": "Duyệt ở bước Ban hành chính",
    },
    "workflow.approve.step_bbt": {
        "resource": "workflow",
        "action": "approve",
        "scope": "bbt",
        "description": "Duyệt ở bước Ban biên tập",
    },
    "workflow.reject.step_truong_phong": {
        "resource": "workflow",
        "action": "reject",
        "scope": "truong_phong",
        "description": "Từ chối ở bước Trưởng phòng",
    },
    "workflow.reject.step_trinh_thi_le": {
        "resource": "workflow",
        "action": "reject",
        "scope": "trinh_thi_le",
        "description": "Từ chối ở bước Ban hành chính",
    },
    "workflow.reject.step_bbt": {
        "resource": "workflow",
        "action": "reject",
        "scope": "bbt",
        "description": "Từ chối ở bước Ban biên tập",
    },
    "collaborator.delete.request": {
        "resource": "collaborator",
        "action": "delete",
        "scope": "request",
        "description": "Gửi yêu cầu ngừng hợp tác",
    },
    "workflow.approve_delete.step_truong_phong": {
        "resource": "workflow",
        "action": "approve_delete",
        "scope": "truong_phong",
        "description": "Duyệt yêu cầu xóa ở bước Trưởng phòng",
    },
    "workflow.approve_delete.step_trinh_thi_le": {
        "resource": "workflow",
        "action": "approve_delete",
        "scope": "trinh_thi_le",
        "description": "Duyệt yêu cầu xóa ở bước Ban hành chính",
    },
    "workflow.approve_delete.step_bbt": {
        "resource": "workflow",
        "action": "approve_delete",
        "scope": "bbt",
        "description": "Duyệt yêu cầu xóa ở bước Ban biên tập",
    },
    "collaborator.delete.execute_any": {
        "resource": "collaborator",
        "action": "delete",
        "scope": "execute_any",
        "description": "Xóa trực tiếp hồ sơ",
    },
    "collaborator.state.deactivate": {
        "resource": "collaborator",
        "action": "deactivate",
        "scope": "all",
        "description": "Vô hiệu hóa cộng tác viên",
    },
    "collaborator.state.activate": {
        "resource": "collaborator",
        "action": "activate",
        "scope": "all",
        "description": "Kích hoạt lại cộng tác viên",
    },
    "workflow.secret.approve": {
        "resource": "workflow",
        "action": "approve",
        "scope": "secret",
        "description": "Duyệt qua email secret",
    },
    "workflow.secret.reject": {
        "resource": "workflow",
        "action": "reject",
        "scope": "secret",
        "description": "Từ chối qua email secret",
    },
    "workflow.secret.approve_delete": {
        "resource": "workflow",
        "action": "approve_delete",
        "scope": "secret",
        "description": "Duyệt yêu cầu xóa qua email secret",
    },
}

ROLE_PERMISSION_MAP: Dict[str, List[str]] = {
    "ANYONE": [
        "collaborator.create",
        "collaborator.view.self_follow",
        "collaborator.update.draft_self",
        "collaborator.reupdate.request",
        "collaborator.delete.request",
    ],
    "TRUONG_PHONG": [
        "collaborator.create",
        "collaborator.view.department",
        "collaborator.update.draft_department",
        "collaborator.reupdate.request",
        "workflow.approve.step_truong_phong",
        "workflow.reject.step_truong_phong",
        "collaborator.delete.request",
        "workflow.approve_delete.step_truong_phong",
    ],
    "TRINH_THI_LE": [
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
    "BBT": [
        "collaborator.view.all",
        "collaborator.update.all",
        "workflow.approve.step_bbt",
        "workflow.reject.step_bbt",
        "collaborator.delete.execute_any",
        "workflow.approve_delete.step_bbt",
    ],
    "XUAN_TOAN": [
        "collaborator.view.all",
        "collaborator.update.all",
        "collaborator.delete.execute_any",
    ],
    "SPECIAL": [
        "workflow.secret.approve",
        "workflow.secret.reject",
        "workflow.secret.approve_delete",
    ],
}

USER_ROLE_MAPPING: Dict[str, List[str]] = {
    "le": ["TRINH_THI_LE", "ANYONE"],
    "loi": ["ANYONE"],
    "do": ["TRUONG_PHONG", "ANYONE"],
    "minhtrung": ["BBT", "ANYONE"],
    "toan": ["XUAN_TOAN", "BBT", "ANYONE"],
}

USER_ID_TO_NAME: Dict[int, str] = {
    UserIdEnum.LE.value: "le",
    UserIdEnum.LOI.value: "loi",
    UserIdEnum.DO.value: "do",
    UserIdEnum.MINH_TRUNG.value: "minhtrung",
    UserIdEnum.TOAN.value: "toan",
}


def _build_role_context(role_code: str) -> RoleContext:
    meta = ROLE_CATALOG.get(role_code, ROLE_CATALOG["ANYONE"])
    return RoleContext(
        code=role_code,
        name=meta.get("name", role_code),
        level=meta.get("level"),
        description=meta.get("description"),
        metadata=meta.get("metadata", {}),
    )


def _build_permission_dto(permission_code: str) -> PermissionDTO:
    meta = PERMISSION_CATALOG.get(permission_code)
    if not meta:
        return PermissionDTO(
            code=permission_code,
            resource="unknown",
            action="unknown",
            scope=None,
            description=None,
            metadata={},
        )
    return PermissionDTO(
        code=permission_code,
        resource=meta["resource"],
        action=meta["action"],
        scope=meta["scope"],
        description=meta["description"],
        metadata=meta.get("metadata", {}),
    )


def _compose_scopes(role_codes: Iterable[str], profile: Optional[Profile]) -> Dict[str, Any]:
    scopes: Dict[str, Any] = {}
    visibility: set[str] = set()

    role_set = set(role_codes)

    if "ANYONE" in role_set:
        visibility.update({"self", "follow"})

    if "TRUONG_PHONG" in role_set:
        visibility.add("department")
        department_ids: set[int] = set()
        dep_pos_list = getattr(profile, "dep_pos", None)
        if isinstance(dep_pos_list, list):
            for dep_pos in dep_pos_list:
                if not isinstance(dep_pos, dict):
                    continue
                department_id = dep_pos.get("department_id")
                if not department_id:
                    department = dep_pos.get("department")
                    if isinstance(department, dict):
                        department_id = department.get("id")
                if department_id:
                    try:
                        department_ids.add(int(department_id))
                    except (TypeError, ValueError):
                        continue
        if department_ids:
            scopes["department_ids"] = sorted(department_ids)

    if role_set.intersection({"TRINH_THI_LE", "BBT", "XUAN_TOAN"}):
        visibility.add("all")

    if visibility:
        scopes["collaborator_visibility"] = sorted(visibility)

    return scopes


def _normalize_role_codes(role_codes: Iterable[str]) -> List[str]:
    normalized = list(dict.fromkeys(role_codes))
    if "ANYONE" not in normalized:
        normalized.insert(0, "ANYONE")
    return normalized


def build_permission_context(
    *,
    user_id: Optional[int],
    profile_id: int,
    role_codes: Iterable[str],
    profile: Optional[Profile] = None,
) -> UserPermissionContext:
    normalized_roles = _normalize_role_codes(role_codes)

    roles = [_build_role_context(code) for code in normalized_roles]

    permission_map: Dict[str, PermissionDTO] = {}
    for role_code in normalized_roles:
        for permission_code in ROLE_PERMISSION_MAP.get(role_code, []):
            permission_map.setdefault(
                permission_code, _build_permission_dto(permission_code)
            )

    scopes = _compose_scopes(normalized_roles, profile)

    return UserPermissionContext(
        user_id=user_id,
        profile_id=profile_id,
        roles=roles,
        permissions=list(permission_map.values()),
        scopes=scopes,
    )


def get_user_roles_mapping() -> Dict[str, List[str]]:
    """Trả về mapping từ user test sang danh sách role codes."""

    return {key: value[:] for key, value in USER_ROLE_MAPPING.items()}


def build_permission_context_for_user(user_name: str) -> UserPermissionContext:
    users = get_user_mapping()
    profiles = get_profile_data_mapping()

    if user_name not in users:
        raise KeyError(
            f"User '{user_name}' không tồn tại trong dữ liệu test."
        )

    profile = profiles[user_name]
    role_codes = USER_ROLE_MAPPING.get(user_name, ["ANYONE"])

    return build_permission_context(
        user_id=users[user_name],
        profile_id=profile.id,
        role_codes=role_codes,
        profile=profile,
    )


def build_permission_context_for_user_id(
    user_id: int,
    *,
    profile_id: Optional[int] = None,
) -> UserPermissionContext:
    user_name = USER_ID_TO_NAME.get(user_id)
    if user_name:
        return build_permission_context_for_user(user_name)

    profile_mapping = get_profile_mapping()
    fallback_profile_id = profile_id
    if fallback_profile_id is None:
        fallback_profile_id = next(iter(profile_mapping.values()), 1)

    return build_permission_context(
        user_id=user_id,
        profile_id=fallback_profile_id,
        role_codes=["ANYONE"],
        profile=None,
    )


def unique_id(base: str) -> str:
    prefix = base.upper()[:3]
    suffix = uuid.uuid4().hex[:6].upper()
    return f"{prefix}{suffix}"


async def prepare_profile_for_test(
    db_session: Any,
) -> None:
    """Chuẩn bị dữ liệu profile cho test.

    Sử dụng session hiện tại thay vì tạo session mới.
    """

    # Sử dụng session hiện tại được truyền vào
    from sqlalchemy import select

    # Kiểm tra tất cả profiles hiện có trong database
    result = await db_session.execute(select(Profile))
    all_profiles = result.scalars().all()

    profile_data = get_profile_data_mapping()
    loi = profile_data["loi"]
    do = profile_data["do"]
    le = profile_data["le"]
    trung = profile_data["minhtrung"]
    toan = profile_data["toan"]


    # Kiểm tra từng profile và chỉ tạo những profile chưa tồn tại
    profiles_to_create = []

    for profile_name, profile_obj in [
        ("loi", loi),
        ("do", do),
        ("le", le),
        ("trung", trung),
        ("toan", toan),
    ]:
        # Kiểm tra bằng query thay vì get() vì có thể có vấn đề với composite key
        existing_query = select(Profile).where(
            Profile.id == profile_obj.id, Profile.user_id == profile_obj.user_id
        )
        existing_result = await db_session.execute(existing_query)
        existing_profile = existing_result.scalar_one_or_none()

        if existing_profile:
            pass
        else:
            profiles_to_create.append(profile_obj)

    # Chỉ tạo profiles nếu có profiles cần tạo
    if profiles_to_create:
        try:
            # Tạo từng profile một để tránh conflict
            for profile in profiles_to_create:
                # Kiểm tra lại trước khi add để tránh duplicate
                existing_query = select(Profile).where(
                    Profile.id == profile.id, Profile.user_id == profile.user_id
                )
                existing_result = await db_session.execute(existing_query)
                existing = existing_result.scalar_one_or_none()

                if not existing:
                    db_session.add(profile)

            await db_session.flush()  # Chỉ flush để có thể query trong cùng transaction

            # Kiểm tra lại sau flush
            result = await db_session.execute(select(Profile))
            all_profiles_after = result.scalars().all()

        except Exception as e:
            await db_session.rollback()
            raise e

    # Kiểm tra nếu department với ID 10 đã tồn tại (user "le" có department ID 10 trong pro_dep_pos)
    existing_department = await db_session.get(Department, 10)
    if not existing_department:
        # Tạo department mới với ID 10 và set pro_id để user "le" (profile ID 50) có thể đề xuất
        department = Department(id=10, name="Ban Tổ chức hành chính", pro_id=50)
        db_session.add(department)

    # Kiểm tra nếu department với ID 29 đã tồn tại (cần cho test_reupdate)
    existing_department_29 = await db_session.get(Department, 29)
    if not existing_department_29:
        # Tạo department mới với ID 29 và set pro_id để user "loi" (profile ID 361) có thể đề xuất
        department_29 = Department(id=29, name="Ban Công nghệ Thông tin", pro_id=361)
        db_session.add(department_29)

    # Kiểm tra nếu department với ID 30 đã tồn tại (cần cho test import collaborator)
    existing_department_30 = await db_session.get(Department, 30)
    if not existing_department_30:
        # Tạo department mới với ID 30 và set pro_id để user "le" (profile ID 50) có thể đề xuất
        department_30 = Department(id=30, name="Phòng Test Import", pro_id=50)
        db_session.add(department_30)

        # Tạo profile trưởng phòng cho department ID 30
        truong_phong_30_query = select(Profile).where(
            Profile.id == 101, Profile.user_id == 301
        )
        truong_phong_30_result = await db_session.execute(truong_phong_30_query)
        existing_truong_phong_30 = truong_phong_30_result.scalar_one_or_none()

        if not existing_truong_phong_30:
            # Tạo profile trưởng phòng với role TPPB (Trưởng phòng phòng ban) cho department ID 30
            truong_phong_30_profile = Profile(
                id=101,
                user_id=301,
                full_name="Trưởng phòng Test Import",
                pro_dep_pos=[
                    {
                        "id": 1000,
                        "label": "",
                        "parent": None,
                        "position": {
                            "level": None,
                            "pos_id": 100,
                            "pos_name": "Trưởng phòng phòng ban",
                            "identifier": "TPPB",
                            "pos_type_id": 1,
                            "pos_management_id": 1000,
                        },
                        "department": {
                            "id": 30,
                            "name": "Phòng Test Import",
                            "note": None,
                            "phone": None,
                            "parent": None,
                            "address": None,
                            "parent_id": None,
                            "created_at": "2024-01-01T00:00:00",
                            "deleted_at": None,
                            "manager_id": None,
                            "updated_at": "2024-01-01T00:00:00",
                        },
                        "department_id": 30,
                        "user_full_name": "Trưởng phòng Test Import",
                        "department_name": "Phòng Test Import",
                        "position_management": {
                            "id": 1000,
                            "level": None,
                            "pos_id": 100,
                            "position": {"id": 100, "name": "Trưởng phòng phòng ban"},
                            "created_at": "2024-01-01T00:00:00",
                            "deleted_at": None,
                            "updated_at": "2024-01-01T00:00:00",
                            "pos_type_id": 1,
                            "position_type": {"id": 1, "identifier": "TPPB"},
                        },
                    }
                ],
                gender=1,
            )
            db_session.add(truong_phong_30_profile)

    # Kiểm tra nếu collaborator type với ID 1 đã tồn tại
    existing_collaborator_type = await db_session.get(CollaboratorType, 1)
    if not existing_collaborator_type:
        # Tạo collaborator type mới với ID 1
        collaborator_type = CollaboratorType(id=1, type="Test Type")
        db_session.add(collaborator_type)

    # Seed thêm các entity cơ bản khác để tests API hoạt động ổn định
    # 1) CollaborativeField, CollaborativeContent, CareMode với ID=1
    try:
        from app.modules.field.domain.models import CollaborativeField
        from app.modules.content.domain.models import CollaborativeContent
        from app.modules.care_mode.domain.models import CareMode

        field1 = await db_session.get(CollaborativeField, 1)
        if not field1:
            from sqlalchemy import text as _text
            await db_session.execute(
                _text(
                    "INSERT INTO collaborative_field (id, field, star) "
                    "VALUES (1, 'Default Field', NULL) "
                    "ON DUPLICATE KEY UPDATE id = id"
                )
            )
        else:
            # Đảm bảo không bị soft-delete
            if getattr(field1, "deleted_at", None):
                field1.deleted_at = None

        content1 = await db_session.get(CollaborativeContent, 1)
        if not content1:
            from sqlalchemy import text as _text
            await db_session.execute(
                _text(
                    "INSERT INTO collaborative_content (id, content) "
                    "VALUES (1, 'Default Content') "
                    "ON DUPLICATE KEY UPDATE id = id"
                )
            )
        else:
            if getattr(content1, "deleted_at", None):
                content1.deleted_at = None

        # Nếu bảng care_mode đã có dữ liệu, không seed thêm để tránh trùng khóa
        from sqlalchemy import select as _select, func as _func
        cm_count = await db_session.scalar(_select(_func.count()).select_from(CareMode))
        if cm_count == 0:
            # Chỉ seed bản mặc định khi bảng đang trống. Dùng ON DUPLICATE để tránh race với request khác
            from sqlalchemy import text as _text
            await db_session.execute(
                _text(
                    "INSERT INTO care_mode (id, mode, `index`) "
                    "VALUES (1, 'Default CareMode', 0) "
                    "ON DUPLICATE KEY UPDATE id = id"
                )
            )
        else:
            # Đảm bảo các bản ghi hiện hữu không bị soft-delete/index null
            caremode1 = await db_session.get(CareMode, 1)
            if caremode1:
                if getattr(caremode1, "deleted_at", None):
                    caremode1.deleted_at = None
                if getattr(caremode1, "index", None) is None:
                    caremode1.index = 0
    except Exception as _seed_ex:
        pass

    # Kiểm tra nếu department với ID 31 đã tồn tại (cần cho test import collaborator với department_id 31)
    existing_department_31 = await db_session.get(Department, 31)
    if not existing_department_31:
        # Tạo department mới với ID 31 và set pro_id để user "le" (profile ID 50) có thể đề xuất
        department_31 = Department(id=31, name="Văn phòng Hà nội", pro_id=50)
        db_session.add(department_31)

        # Tạo profile trưởng phòng cho department ID 31
        truong_phong_31_query = select(Profile).where(
            Profile.id == 102, Profile.user_id == 302
        )
        truong_phong_31_result = await db_session.execute(truong_phong_31_query)
        existing_truong_phong_31 = truong_phong_31_result.scalar_one_or_none()

        if not existing_truong_phong_31:
            # Tạo profile trưởng phòng với role TPPB (Trưởng phòng phòng ban) cho department ID 31
            truong_phong_31_profile = Profile(
                id=102,
                user_id=302,
                full_name="Trưởng phòng Văn phòng Hà nội",
                pro_dep_pos=[
                    {
                        "id": 1001,
                        "label": "",
                        "parent": None,
                        "position": {
                            "level": None,
                            "pos_id": 101,
                            "pos_name": "Trưởng phòng phòng ban",
                            "identifier": "TPPB",
                            "pos_type_id": 1,
                            "pos_management_id": 1001,
                        },
                        "department": {
                            "id": 31,
                            "name": "Văn phòng Hà nội",
                            "note": None,
                            "phone": None,
                            "parent": None,
                            "address": None,
                            "parent_id": None,
                            "created_at": "2024-01-01T00:00:00",
                            "deleted_at": None,
                            "manager_id": None,
                            "updated_at": "2024-01-01T00:00:00",
                        },
                        "department_id": 31,
                        "user_full_name": "Trưởng phòng Văn phòng Hà nội",
                        "department_name": "Văn phòng Hà nội",
                        "position_management": {
                            "id": 1001,
                            "level": None,
                            "pos_id": 101,
                            "position": {"id": 101, "name": "Trưởng phòng phòng ban"},
                            "created_at": "2024-01-01T00:00:00",
                            "deleted_at": None,
                            "updated_at": "2024-01-01T00:00:00",
                            "pos_type_id": 1,
                            "position_type": {"id": 1, "identifier": "TPPB"},
                        },
                    }
                ],
                gender=1,
            )
            db_session.add(truong_phong_31_profile)
            await db_session.flush()  # Flush để đảm bảo profile được commit

    # Kiểm tra và tạo department "Văn phòng Hà nội" cho test import (với ID tự động)
    from sqlalchemy import select

    van_phong_hn_query = select(Department).where(Department.name == "Văn phòng Hà nội")
    van_phong_hn_result = await db_session.execute(van_phong_hn_query)
    existing_van_phong_hn = van_phong_hn_result.scalar_one_or_none()

    if not existing_van_phong_hn:
        # Tạo department "Văn phòng Hà nội" với pro_id để user "le" có thể đề xuất
        van_phong_hn = Department(name="Văn phòng Hà nội", pro_id=50)
        db_session.add(van_phong_hn)
        await db_session.flush()  # Flush để lấy ID được tạo

        # Tạo profile trưởng phòng cho department "Văn phòng Hà nội"
        # Kiểm tra xem đã có profile trưởng phòng chưa
        truong_phong_query = select(Profile).where(
            Profile.id == 100, Profile.user_id == 300
        )
        truong_phong_result = await db_session.execute(truong_phong_query)
        existing_truong_phong = truong_phong_result.scalar_one_or_none()

        if not existing_truong_phong:
            # Tạo profile trưởng phòng với role TPPB (Trưởng phòng phòng ban)
            truong_phong_profile = Profile(
                id=100,
                user_id=300,
                full_name="Trưởng phòng Văn phòng Hà nội",
                pro_dep_pos=[
                    {
                        "id": 999,
                        "label": "",
                        "parent": None,
                        "position": {
                            "level": None,
                            "pos_id": 99,
                            "pos_name": "Trưởng phòng phòng ban",
                            "identifier": "TPPB",
                            "pos_type_id": 1,
                            "pos_management_id": 999,
                        },
                        "department": {
                            "id": van_phong_hn.id,
                            "name": "Văn phòng Hà nội",
                            "note": None,
                            "phone": None,
                            "parent": None,
                            "address": None,
                            "parent_id": None,
                            "created_at": "2024-01-01T00:00:00",
                            "deleted_at": None,
                            "manager_id": None,
                            "updated_at": "2024-01-01T00:00:00",
                        },
                        "department_id": van_phong_hn.id,
                        "user_full_name": "Trưởng phòng Văn phòng Hà nội",
                        "department_name": "Văn phòng Hà nội",
                        "position_management": {
                            "id": 999,
                            "level": None,
                            "pos_id": 99,
                            "position": {"id": 99, "name": "Trưởng phòng phòng ban"},
                            "created_at": "2024-01-01T00:00:00",
                            "deleted_at": None,
                            "updated_at": "2024-01-01T00:00:00",
                            "pos_type_id": 1,
                            "position_type": {"id": 1, "identifier": "TPPB"},
                        },
                    }
                ],
                gender=1,
            )
            db_session.add(truong_phong_profile)

    try:
        await db_session.flush()  # Flush để đảm bảo data được tạo nhưng không commit

        # Kiểm tra lại profile 'le' sau khi flush bằng query
        le_check_query = select(Profile).where(Profile.id == 50, Profile.user_id == 242)
        le_check_result = await db_session.execute(le_check_query)
        le_check = le_check_result.scalar_one_or_none()

    except Exception as e:
        await db_session.rollback()
        raise e

    # Đảm bảo dữ liệu seed được commit để các session khác (trong request) có thể nhìn thấy
    try:
        await db_session.commit()
    except Exception as e:
        await db_session.rollback()
        raise e


# ==================== ENHANCED AUTHENTICATION TESTING ====================


def create_user_context_from_name(user_name: str) -> dict[str, Any]:
    """Tạo user context từ user name để sử dụng với authentication testing

    Args:
        user_name: Tên user (le, loi, do, minhtrung, toan)

    Returns:
        Dict chứa thông tin user context

    Raises:
        KeyError: Nếu user_name không tồn tại
    """
    users = get_user_mapping()
    profiles = get_profile_data_mapping()

    if user_name not in users:
        raise KeyError(
            f"User '{user_name}' không tồn tại. Available users: {list(users.keys())}"
        )

    user_id = users[user_name]
    profile_data = profiles[user_name]

    # Lấy token từ UserToken enum
    token_mapping = {
        "le": UserToken.LE.value,
        "loi": UserToken.LOI.value,
        "do": UserToken.DO.value,
        "minhtrung": UserToken.MINH_TRUNG.value,
    }

    token = token_mapping.get(user_name, UserToken.LE.value)  # Default fallback

    return {
        "user_id": user_id,
        "profile_id": profile_data.id,
        "full_name": profile_data.full_name,
        "token": token,
        "service_id": "collaborator-service",
    }


def create_auth_headers_for_user(user_name: str) -> dict[str, str]:
    """Tạo authentication headers cho user cụ thể

    Args:
        user_name: Tên user

    Returns:
        Dict chứa authentication headers cần thiết
    """
    user_context = create_user_context_from_name(user_name)

    # Tạo JWT token
    auth_token = jwt.encode(
        {"id": user_context["user_id"], "exp": 9999999999},
        "1c3250a8b4ef726852b2e7f88036390ee4b331238ebb5210005d4d95aa39c59a",
        algorithm="HS256",
    )

    return {
        "service-management-id": user_context["service_id"],
        "user-token": user_context["token"],
        "Authorization": f"Bearer {auth_token}",
        "user-id": str(user_context["user_id"]),  # Cho override middleware
        "content-type": "application/json; charset=utf-8",
        "accept": "application/json",
    }


def get_available_test_users() -> list[str]:
    """Lấy danh sách các test users có sẵn

    Returns:
        List các user names có thể sử dụng trong tests
    """
    return list(get_user_mapping().keys())


def create_user_context_mapping() -> dict[str, dict[str, Any]]:
    """Tạo mapping từ user name sang UserContext data

    Returns:
        Dict mapping user names to UserContext data
    """
    users = get_user_mapping()
    profiles = get_profile_data_mapping()
    tokens = get_token_mapping()

    context_mapping = {}

    for user_name in users.keys():
        user_id = users[user_name]
        profile_data = profiles[user_name]
        token = tokens.get(user_name, "")

        context_mapping[user_name] = {
            "user_id": user_id,
            "profile_id": profile_data.id,
            "full_name": profile_data.full_name,
            "token": token,
            "service_id": "collaborator-service",
        }

    return context_mapping


def get_user_permissions_mapping() -> dict[str, list[str]]:
    """Lấy mapping từ user name sang danh sách permissions

    Returns:
        Dict mapping user names to their permissions
    """
    permissions_mapping: dict[str, list[str]] = {}
    for user_name in get_user_mapping().keys():
        context = build_permission_context_for_user(user_name)
        permissions_mapping[user_name] = context.list_permission_codes()
    return permissions_mapping


def get_user_departments_mapping() -> dict[str, list[dict[str, Any]]]:
    """Lấy mapping từ user name sang danh sách departments

    Returns:
        Dict mapping user names to their departments
    """
    profiles = get_profile_data_mapping()
    departments_mapping = {}

    for user_name, profile in profiles.items():
        departments = []

        # Lấy departments từ dep_pos
        for dep_pos in profile.dep_pos:
            department = dep_pos.get("department", {})
            if department:
                departments.append(
                    {
                        "id": department.get("id"),
                        "name": department.get("name"),
                        "position": dep_pos.get("position", {}).get("pos_name", ""),
                        "position_id": dep_pos.get("position", {}).get("pos_id"),
                    }
                )

        departments_mapping[user_name] = departments

    return departments_mapping


def validate_authentication_headers(headers: dict[str, str]) -> dict[str, Any]:
    """Validate authentication headers

    Args:
        headers: Dict chứa headers để validate

    Returns:
        Dict chứa kết quả validation với các keys:
        - is_valid: bool
        - missing_headers: list[str]
        - errors: list[str]
    """
    required_headers = [
        "service-management-id",
        "user-token",
        "Authorization",
        "user-id",
    ]

    missing_headers = []
    errors = []

    # Kiểm tra headers bắt buộc
    for header in required_headers:
        if header not in headers:
            missing_headers.append(header)
        elif not headers[header]:
            errors.append(f"Header '{header}' is empty")

    # Kiểm tra format của Authorization header
    if "Authorization" in headers:
        auth_header = headers["Authorization"]
        if not auth_header.startswith("Bearer "):
            errors.append("Authorization header must start with 'Bearer '")
        elif len(auth_header.split(" ")) != 2:
            errors.append("Authorization header format is invalid")

    # Kiểm tra user-id có phải là số không
    if "user-id" in headers:
        try:
            int(headers["user-id"])
        except ValueError:
            errors.append("user-id header must be a valid integer")

    is_valid = len(missing_headers) == 0 and len(errors) == 0

    return {
        "is_valid": is_valid,
        "missing_headers": missing_headers,
        "errors": errors,
    }


def create_test_client_with_auth(base_client: Any, user_name: str) -> Any:
    """Tạo test client với authentication headers được setup sẵn

    Args:
        base_client: Base client instance
        user_name: Tên user để authenticate

    Returns:
        Client instance với authentication headers
    """
    headers = create_auth_headers_for_user(user_name)

    # Update client headers nếu có method headers
    if hasattr(base_client, "headers"):
        base_client.headers.update(headers)

    return base_client


def get_user_context_by_role(role: str) -> dict[str, Any]:
    """Lấy user context dựa trên role

    Args:
        role: Role name (admin, manager, editor, user)

    Returns:
        Dict chứa user context phù hợp với role

    Raises:
        ValueError: Nếu role không được hỗ trợ
    """
    role_to_user_mapping = {
        "admin": "do",  # PHAN NGHỆ ĐÔ - Trưởng ban CNTT
        "manager": "le",  # TRỊNH THỊ LỆ - Phó Trưởng ban
        "editor": "minhtrung",  # ĐINH MINH TRUNG - Phó Tổng Biên tập
        "team_lead": "loi",  # NGUYỄN VĂN LỢI - Tổ trưởng
        "user": "toan",  # TRẦN XUÂN TOÀN - Basic user
    }

    user_name = role_to_user_mapping.get(role)
    if not user_name:
        available_roles = list(role_to_user_mapping.keys())
        raise ValueError(
            f"Role '{role}' không được hỗ trợ. Available roles: {available_roles}"
        )

    return create_user_context_from_name(user_name)
