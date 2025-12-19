
import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.department.domain.models import Department
from app.modules.profile.domain.models import Profile

# Import fixtures from conftest
# client_with_user và db_session sẽ được thay thế bằng client_with_user và db_session

BASE_URL = "/departments"


@pytest.fixture(scope="session")
async def setup_test_profile(db_session_shared: AsyncSession) -> Profile:
    """Fixture để tạo profile test cho user_id=1 - session scope để tái sử dụng."""
    # Kiểm tra xem profile đã tồn tại chưa để tránh tạo lại
    existing_profile = await db_session_shared.get(Profile, (1, 1))  # (id, user_id)
    if existing_profile:
        return existing_profile

    try:
        profile = Profile(
            id=1,
            user_id=1,
            full_name="Test User",
            pro_dep_pos=[{"position": {"identifier": "ANYONE"}}],  # Default role
        )
        db_session_shared.add(profile)
        await db_session_shared.commit()
        return profile
    except Exception:
        # Nếu có lỗi (có thể do race condition), rollback và thử lấy lại
        await db_session_shared.rollback()
        existing_profile = await db_session_shared.get(Profile, (1, 1))
        if existing_profile:
            return existing_profile
        raise


@pytest.mark.asyncio
async def test_create_department(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test creating a department."""
    department_data = {"name": "Phòng Công nghệ", "pro_id": None}
    response = await client_with_user.post(BASE_URL, json=department_data)
    assert response.status_code == status.HTTP_201_CREATED
    json_response = response.json()
    assert json_response["data"]["name"] == department_data["name"]
    assert "id" in json_response["data"]


@pytest.mark.asyncio
async def test_create_department_with_pro_id(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test creating a department with pro_id (ban biên tập)."""
    # Cập nhật profile hiện có với role ban biên tập
    setup_test_profile.pro_dep_pos = [{"position": {"identifier": "BBT"}}]
    setup_test_profile.full_name = "Ban Biên Tập Test"
    merged_profile = await db_session.merge(setup_test_profile)
    await db_session.commit()

    department_data = {"name": "Phòng Biên Tập", "pro_id": 1}
    response = await client_with_user.post(BASE_URL, json=department_data)
    assert response.status_code == status.HTTP_201_CREATED
    json_response = response.json()
    assert json_response["data"]["name"] == department_data["name"]
    assert json_response["data"]["pro_id"] == 1


@pytest.mark.asyncio
async def test_create_department_invalid_pro_id(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test creating department with invalid pro_id."""
    # Sử dụng user_id=1 mặc định từ setup_test_profile fixture
    department_data = {"name": "Phòng Test", "pro_id": 999999}  # Sử dụng ID rất cao để tránh conflict với tests khác
    response = await client_with_user.post(BASE_URL, json=department_data)

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_get_all_departments(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test getting all departments with pagination."""
    # Create test data
    dep1 = Department(name="Phòng Nhân sự")
    dep2 = Department(name="Phòng Kế toán")
    dep3 = Department(name="Phòng Marketing")
    db_session.add_all([dep1, dep2, dep3])
    await db_session.commit()

    response = await client_with_user.get(BASE_URL)
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    assert json_response["metadata"]["total_items"] == 3
    assert len(json_response["data"]) == 3


@pytest.mark.asyncio
async def test_get_departments_with_search(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test getting departments with search filter."""
    # Create test data
    dep1 = Department(name="Phòng Nhân sự")
    dep2 = Department(name="Phòng Kế toán")
    dep3 = Department(name="Phòng Marketing")
    db_session.add_all([dep1, dep2, dep3])
    await db_session.commit()

    # Search for "Nhân"
    response = await client_with_user.get(f"{BASE_URL}?name=Nhân")
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    assert json_response["metadata"]["total_items"] == 1
    assert json_response["data"][0]["name"] == "Phòng Nhân sự"


@pytest.mark.asyncio
async def test_get_departments_with_pagination(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test getting departments with pagination parameters."""
    # Create test data
    departments = [Department(name=f"Phòng {i}") for i in range(1, 11)]
    db_session.add_all(departments)
    await db_session.commit()

    # Test pagination: page 1, page_size 5
    response = await client_with_user.get(f"{BASE_URL}?page=1&page_size=5")
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    assert json_response["metadata"]["total_items"] == 10
    assert len(json_response["data"]) == 5
    assert json_response["metadata"]["current_page"] == 1


@pytest.mark.asyncio
async def test_get_department_by_id(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test getting a department by ID."""
    department = Department(name="Phòng Test")
    db_session.add(department)
    await db_session.commit()
    await db_session.refresh(department)

    response = await client_with_user.get(f"{BASE_URL}/{department.id}")
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    assert json_response["data"]["name"] == "Phòng Test"
    assert json_response["data"]["id"] == department.id


@pytest.mark.asyncio
async def test_get_department_not_found(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test getting a non-existent department."""
    response = await client_with_user.get(f"{BASE_URL}/9999")
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_update_department(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test updating a department."""
    department = Department(name="Phòng Cũ")
    db_session.add(department)
    await db_session.commit()
    await db_session.refresh(department)

    update_data = {"name": "Phòng Mới"}
    response = await client_with_user.put(
        f"{BASE_URL}/{department.id}", json=update_data
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    json_response = response.json()
    assert json_response["data"]["name"] == "Phòng Mới"


@pytest.mark.asyncio
async def test_update_department_with_pro_id(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test updating department with pro_id."""
    # Cập nhật profile từ fixture để có role ban biên tập
    profile = setup_test_profile
    profile.pro_dep_pos = [{"position": {"identifier": "BBT"}}]
    profile.full_name = "Ban Biên Tập Test"

    department = Department(name="Phòng Test")
    db_session.add(department)
    await db_session.commit()
    await db_session.refresh(department)

    update_data = {"name": "Phòng Updated", "pro_id": 1}
    response = await client_with_user.put(
        f"{BASE_URL}/{department.id}", json=update_data
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    json_response = response.json()
    assert json_response["data"]["pro_id"] == 1


@pytest.mark.asyncio
async def test_update_department_not_found(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test updating a non-existent department."""
    update_data = {"name": "Phòng Không Tồn Tại"}
    response = await client_with_user.put(f"{BASE_URL}/9999", json=update_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_delete_department(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test deleting a department."""
    department = Department(name="Phòng Sẽ Xóa")
    db_session.add(department)
    await db_session.commit()
    await db_session.refresh(department)

    response = await client_with_user.delete(f"{BASE_URL}/{department.id}")
    assert response.status_code == status.HTTP_202_ACCEPTED
    json_response = response.json()
    assert json_response["data"]["name"] == "Phòng Sẽ Xóa"


@pytest.mark.asyncio
async def test_delete_department_not_found(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test deleting a non-existent department."""
    response = await client_with_user.delete(f"{BASE_URL}/9999")
    assert response.status_code == status.HTTP_404_NOT_FOUND


# ============================================================================
# Test các endpoint đặc biệt với factory pattern
# ============================================================================


@pytest.mark.asyncio
async def test_get_list_department_to_assign(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test getting departments for assignment to collaborators."""
    # Cập nhật profile từ fixture để có role ban biên tập
    profile = setup_test_profile
    profile.pro_dep_pos = [{"position": {"identifier": "BBT"}}]
    profile.full_name = "Ban Biên Tập Test"

    # Tạo departments với pro_id (có ban biên tập)
    dep1 = Department(name="Phòng Có BBT 1", pro_id=1)
    dep2 = Department(name="Phòng Có BBT 2", pro_id=1)
    dep3 = Department(name="Phòng Không BBT")  # Không có pro_id
    db_session.add_all([dep1, dep2, dep3])
    await db_session.commit()

    response = await client_with_user.get(f"{BASE_URL}/list-department-to-assign")
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    # Chỉ lấy departments có pro_id
    assert json_response["metadata"]["total_items"] == 2


@pytest.mark.asyncio
async def test_get_list_department_to_assign_with_search(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test getting departments for assignment with search filter."""
    # Cập nhật profile từ fixture để có role ban biên tập
    profile = setup_test_profile
    profile.pro_dep_pos = [{"position": {"identifier": "BBT"}}]
    profile.full_name = "Ban Biên Tập Test"

    # Tạo departments với pro_id
    dep1 = Department(name="Phòng Nhân sự", pro_id=1)
    dep2 = Department(name="Phòng Kế toán", pro_id=1)
    db_session.add_all([dep1, dep2])
    await db_session.commit()

    # Search for "Nhân"
    response = await client_with_user.get(
        f"{BASE_URL}/list-department-to-assign?name=Nhân"
    )
    if response.status_code != status.HTTP_200_OK:
        print(f"Response status: {response.status_code}")
        print(f"Response content: {response.text}")
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    assert json_response["metadata"]["total_items"] == 1
    assert json_response["data"][0]["name"] == "Phòng Nhân sự"


@pytest.mark.asyncio
async def test_get_list_banbientap(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test getting list of ban biên tập."""
    # Cập nhật profile để có role ban biên tập
    profile = setup_test_profile
    profile.pro_dep_pos = [{"position": {"identifier": "BBT"}}]
    profile.full_name = "Ban Biên Tập Test"
    await db_session.commit()

    response = await client_with_user.get(f"{BASE_URL}/banbientap")
    assert response.status_code == status.HTTP_200_OK
    json_response = response.json()
    assert "data" in json_response


@pytest.mark.asyncio
async def test_assign_department_in_charge(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test assigning departments to profile in charge."""
    # Lấy profile từ db_session hiện tại thay vì sử dụng trực tiếp từ fixture
    profile = await db_session.get(Profile, (setup_test_profile.id, setup_test_profile.user_id))
    if not profile:
        # Nếu không tìm thấy, tạo mới trong session hiện tại
        profile = Profile(
            id=setup_test_profile.id,
            user_id=setup_test_profile.user_id,
            full_name="Ban Biên Tập Test",
            pro_dep_pos=[{"position": {"identifier": "BBT"}}]
        )
        db_session.add(profile)
    else:
        # Cập nhật profile để có role ban biên tập
        profile.pro_dep_pos = [{"position": {"identifier": "BBT"}}]
        profile.full_name = "Ban Biên Tập Test"

    await db_session.commit()
    await db_session.refresh(profile)

    # Tạo departments
    dep1 = Department(name="Phòng 1")
    dep2 = Department(name="Phòng 2")
    db_session.add_all([dep1, dep2])
    await db_session.commit()
    await db_session.refresh(dep1)
    await db_session.refresh(dep2)

    # Assign departments
    assign_data = {"dep_ids": [dep1.id, dep2.id]}
    response = await client_with_user.post(
        f"{BASE_URL}/profile/{profile.id}/department-in-charge", json=assign_data
    )
    if response.status_code != status.HTTP_201_CREATED:
        print(f"Response status: {response.status_code}")
        print(f"Response content: {response.text}")
    assert response.status_code == status.HTTP_201_CREATED
    json_response = response.json()
    assert json_response["data"] is True


@pytest.mark.asyncio
async def test_assign_department_in_charge_invalid_profile(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test assigning departments to invalid profile."""
    # Tạo departments
    dep1 = Department(name="Phòng 1")
    db_session.add(dep1)
    await db_session.commit()
    await db_session.refresh(dep1)

    # Try to assign to non-existent profile
    assign_data = {"dep_ids": [dep1.id]}
    response = await client_with_user.post(
        f"{BASE_URL}/profile/999/department-in-charge", json=assign_data
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
async def test_assign_department_in_charge_profile_without_bbt_role(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test assigning departments to profile without ban biên tập role."""
    # Tạo profile KHÔNG có role ban biên tập
    profile = Profile(
        id=2,
        user_id=2,
        full_name="Regular User",
        pro_dep_pos='[{"position": {"identifier": "USER"}}]',  # Không phải BTT
    )
    db_session.add(profile)

    # Tạo departments
    dep1 = Department(name="Phòng 1")
    db_session.add(dep1)
    await db_session.commit()
    await db_session.refresh(dep1)

    # Try to assign departments
    assign_data = {"dep_ids": [dep1.id]}
    response = await client_with_user.post(
        f"{BASE_URL}/profile/{profile.id}/department-in-charge", json=assign_data
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


# ============================================================================
# Test edge cases và validation
# ============================================================================


@pytest.mark.asyncio
async def test_create_department_empty_name(client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile) -> None:
    """Test creating department with empty name."""
    department_data = {"name": "", "pro_id": None}
    response = await client_with_user.post(BASE_URL, json=department_data)
    # Pydantic validation should catch this
    assert response.status_code in [
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        status.HTTP_400_BAD_REQUEST,
    ]


@pytest.mark.asyncio
async def test_create_department_name_too_long(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test creating department with name too long."""
    long_name = "A" * 300  # Longer than 255 chars
    department_data = {"name": long_name, "pro_id": None}
    response = await client_with_user.post(BASE_URL, json=department_data)
    # Pydantic validation should catch this
    assert response.status_code in [
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        status.HTTP_400_BAD_REQUEST,
    ]


@pytest.mark.asyncio
async def test_update_department_partial_data(
    client_with_user: AsyncClient, db_session: AsyncSession, setup_test_profile: Profile
) -> None:
    """Test updating department with partial data."""
    department = Department(name="Phòng Cũ", pro_id=None)
    db_session.add(department)
    await db_session.commit()
    await db_session.refresh(department)

    # Update only name
    update_data = {"name": "Phòng Mới"}
    response = await client_with_user.put(
        f"{BASE_URL}/{department.id}", json=update_data
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    json_response = response.json()
    assert json_response["data"]["name"] == "Phòng Mới"
    assert json_response["data"]["pro_id"] is None

    # Test updating pro_id only
    update_data = {"pro_id": None}
    response = await client_with_user.put(
        f"{BASE_URL}/{department.id}", json=update_data
    )
    assert response.status_code == status.HTTP_202_ACCEPTED
    json_response = response.json()
    assert json_response["data"]["pro_id"] is None
