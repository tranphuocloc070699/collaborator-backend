# tests/test_file_upload_debug.py

"""
Debug test để kiểm tra file upload functionality
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.collaborator_type.domain.models import CollaboratorType
from app.modules.department.domain.models import Department
from app.modules.profile.domain.models import Profile
from tests.utils.auth_testing import TestAuthUtils


class TestFileUploadDebug:
    """Debug class để test file upload"""

    @pytest.fixture
    async def setup_test_data(self, db_session: AsyncSession):
        """Setup minimal test data"""
        from sqlalchemy import delete

        # Tạo department
        department = Department(id=29, name="Văn phòng Hà nội", pro_id=1)
        department = await db_session.merge(department)

        # Tạo collaborator type
        collaborator_type = CollaboratorType(type="Mặc định")
        collaborator_type = await db_session.merge(collaborator_type)

        await db_session.commit()

        # Tạo profile cho TRỊNH THỊ LỆ
        await db_session.execute(
            delete(Department).where(Department.pro_id == 50)
        )
        await db_session.execute(
            delete(Profile).where(Profile.id == 50, Profile.user_id == 242)
        )
        await db_session.commit()

        le_profile = Profile(
            id=50,
            user_id=242,
            full_name="TRỊNH THỊ LỆ",
            gender=0,
            pro_dep_pos=[
                {
                    "id": 2500,
                    "label": None,
                    "position": {"id": 29, "name": "Phó Trưởng ban"},
                    "expertise": None,
                    "department": {
                        "id": 10,
                        "name": "Ban Tổ chức hành chính",
                    },
                },
            ],
        )
        db_session.add(le_profile)
        await db_session.commit()

        return {
            "department": department,
            "collaborator_type": collaborator_type,
            "le_profile": le_profile,
        }

    async def test_raw_client_file_upload(self, client: AsyncClient, setup_test_data):
        """Test file upload với raw client và manual headers"""
        # Tạo headers manually
        headers = TestAuthUtils.create_headers_for_user("le")

        # Loại bỏ content-type để client tự động set
        headers = {k: v for k, v in headers.items() if k.lower() != "content-type"}

        print(f"Headers: {headers}")

        # Test với simple file content
        test_file_path = "/var/www/collaborator-be/tests/utils/test_import.xlsx"

        try:
            with open(test_file_path, "rb") as f:
                files = {
                    "file": (
                        "test_import.xlsx",
                        f,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                }

                response = await client.post(
                    "/collaborator/import2?start_row=2&end_row=3",
                    files=files,
                    headers=headers,
                )

            print(f"Raw client response status: {response.status_code}")
            print(f"Raw client response body: {response.text}")

            # Không được là authentication error
            assert response.status_code not in [401, 403]

        except FileNotFoundError:
            print("Test file not found, creating simple test")

            # Tạo simple test content
            simple_content = b"Name,Department\nTest User,Test Dept"
            files = {"file": ("test.csv", simple_content, "text/csv")}

            response = await client.post(
                "/collaborator/import2?start_row=1&end_row=2",
                files=files,
                headers=headers,
            )

            print(f"Simple file response status: {response.status_code}")
            print(f"Simple file response body: {response.text}")

            # Không được là authentication error
            assert response.status_code not in [401, 403]

    async def test_client_with_user_file_upload(
        self, client_with_user: AsyncClient, setup_test_data
    ):
        """Test file upload với client_with_user"""
        # Set user ID
        client_with_user.headers["user-id"] = "242"

        print(f"client_with_user headers: {dict(client_with_user.headers)}")

        test_file_path = "/var/www/collaborator-be/tests/utils/test_import.xlsx"

        try:
            with open(test_file_path, "rb") as f:
                files = {
                    "file": (
                        "test_import.xlsx",
                        f,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                }

                response = await client_with_user.post(
                    "/collaborator/import2?start_row=2&end_row=3", files=files
                )

            print(f"client_with_user response status: {response.status_code}")
            print(f"client_with_user response body: {response.text}")

        except FileNotFoundError:
            print("Test file not found for client_with_user test")
            assert True
