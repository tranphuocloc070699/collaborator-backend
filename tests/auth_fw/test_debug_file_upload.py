# tests/test_debug_file_upload.py

"""
Debug test for file upload issue
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.collaborator_type.domain.models import CollaboratorType
from app.modules.department.domain.models import Department
from app.modules.profile.domain.models import Profile
from tests.utils.auth_testing import TestAuthUtils


class TestDebugFileUpload:
    """Debug file upload"""

    @pytest.fixture
    async def setup_test_data(self, db_session: AsyncSession):
        """Setup test data"""
        from sqlalchemy import delete

        # Tạo department
        department = Department(id=29, name="Văn phòng Hà nội", pro_id=1)
        department = await db_session.merge(department)

        # Tạo collaborator type
        collaborator_type = CollaboratorType(type="Mặc định")
        collaborator_type = await db_session.merge(collaborator_type)

        await db_session.commit()

        # Cleanup profile/quản lý FK trước khi tạo mới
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

    async def test_debug_auth_client_file_upload(
        self, auth_client_le: AsyncClient, setup_test_data
    ):
        """Debug AuthenticatedTestClient file upload"""
        print("\n=== Debug AuthenticatedTestClient File Upload ===")

        # Test với bytes content trực tiếp
        file_content = b"Name,Department\nTest User,Test Dept"
        files = {"file": ("test.csv", file_content, "text/csv")}

        print("Testing with bytes content...")
        response = await auth_client_le.post(
            "/collaborator/import2?start_row=1&end_row=2", files=files
        )

        print(f"Bytes content response: {response.status_code}")
        print(f"Response body: {response.text}")

        # Test với file handle
        test_file_path = "/var/www/collaborator-be/tests/utils/test_import.xlsx"

        try:
            print("\nTesting with file handle...")
            with open(test_file_path, "rb") as f:
                files = {
                    "file": (
                        "test_import.xlsx",
                        f,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                }

                response = await auth_client_le.post(
                    "/collaborator/import2?start_row=2&end_row=3", files=files
                )

            print(f"File handle response: {response.status_code}")
            print(f"Response body: {response.text}")

        except FileNotFoundError:
            print("Test file not found")

    async def test_debug_raw_client_comparison(
        self, client: AsyncClient, setup_test_data
    ):
        """Debug raw client for comparison"""
        print("\n=== Debug Raw Client Comparison ===")

        # Tạo headers manually
        headers = TestAuthUtils.create_headers_for_user("le")
        headers = {k: v for k, v in headers.items() if k.lower() != "content-type"}

        # Test với bytes content
        file_content = b"Name,Department\nTest User,Test Dept"
        files = {"file": ("test.csv", file_content, "text/csv")}

        print("Raw client with bytes content...")
        response = await client.post(
            "/collaborator/import2?start_row=1&end_row=2", files=files, headers=headers
        )

        print(f"Raw client bytes response: {response.status_code}")
        print(f"Response body: {response.text}")

        # Test với file handle
        test_file_path = "/var/www/collaborator-be/tests/utils/test_import.xlsx"

        try:
            print("\nRaw client with file handle...")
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

            print(f"Raw client file response: {response.status_code}")
            print(f"Response body: {response.text}")

        except FileNotFoundError:
            print("Test file not found")
