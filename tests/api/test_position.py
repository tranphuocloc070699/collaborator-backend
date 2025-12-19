
import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.position.domain.models import Position
from app.modules.profile.domain.models import Profile

# Import fixtures from conftest
# client_with_user và db_session sẽ được thay thế bằng client_with_user và db_session

BASE_URL = "/positions"


@pytest.fixture(scope="session")
async def setup_test_profile(db_session_shared: AsyncSession) -> Profile:
    """Fixture để tạo profile test cho user_id=1 - session scope để tái sử dụng."""
    # Kiểm tra xem profile đã tồn tại chưa để tránh tạo lại
    existing_profile = await db_session_shared.get(Profile, (1, 1))  # (id, user_id)
    if existing_profile:
        return existing_profile

    # Tạo profile mới nếu chưa tồn tại
    try:
        profile = Profile(
            id=1,
            user_id=1,
            full_name="Test User",
            pro_dep_pos=[{"position": {"identifier": "ANYONE"}}],  # Default role
        )
        db_session_shared.add(profile)
        await db_session_shared.commit()
        await db_session_shared.refresh(profile)
        return profile
    except Exception:
        # Nếu có lỗi (có thể do race condition), rollback và thử lấy lại
        await db_session_shared.rollback()
        existing_profile = await db_session_shared.get(Profile, (1, 1))
        if existing_profile:
            return existing_profile
        raise


@pytest.fixture(scope="session")
async def setup_test_positions(db_session_shared: AsyncSession) -> list[Position]:
    """Fixture để tạo test positions - session scope để tái sử dụng."""
    from sqlalchemy import select

    # Kiểm tra xem positions đã tồn tại chưa
    stmt = select(Position).where(Position.id.in_([1, 2, 3, 4, 5]))
    result = await db_session_shared.execute(stmt)
    existing_positions = result.scalars().all()

    if len(existing_positions) >= 5:
        return list(existing_positions)

    positions = [
        Position(id=1, name="Giám đốc", identifier="GD"),
        Position(id=2, name="Phó giám đốc", identifier="PGD"),
        Position(id=3, name="Trưởng phòng", identifier="TP"),
        Position(id=4, name="Nhân viên", identifier="NV"),
        Position(id=5, name="Thực tập sinh", identifier="TTS"),
    ]

    for position in positions:
        db_session_shared.add(position)
    await db_session_shared.commit()
    return positions


@pytest.mark.asyncio
async def test_get_positions_paginated(
    client_with_user: AsyncClient,
    db_session: AsyncSession,
    setup_test_profile: Profile,
    setup_test_positions: list[Position]
) -> None:
    """Test lấy danh sách positions với pagination."""
    response = await client_with_user.get(f"{BASE_URL}/")
    assert response.status_code == status.HTTP_200_OK

    json_response = response.json()

    # Response có cấu trúc DataResponse với metadata
    assert "code" in json_response
    assert "data" in json_response
    assert "message" in json_response
    assert "metadata" in json_response

    assert json_response["code"] == "200"
    assert json_response["message"] == "Success"

    # Kiểm tra metadata pagination
    metadata = json_response["metadata"]
    assert "current_page" in metadata
    assert "page_size" in metadata
    assert "total_items" in metadata

    # Kiểm tra có ít nhất 5 positions được tạo
    assert metadata["total_items"] >= 5
    assert len(json_response["data"]) >= 5


@pytest.mark.asyncio
async def test_get_positions_with_pagination_params(
    client_with_user: AsyncClient,
    db_session: AsyncSession,
    setup_test_profile: Profile,
    setup_test_positions: list[Position]
) -> None:
    """Test lấy danh sách positions với pagination parameters."""
    response = await client_with_user.get(f"{BASE_URL}/?page=1&page_size=2")
    assert response.status_code == status.HTTP_200_OK

    json_response = response.json()
    assert json_response["code"] == "200"
    assert json_response["metadata"]["current_page"] == 1
    assert json_response["metadata"]["page_size"] == 2
    assert len(json_response["data"]) <= 2


@pytest.mark.asyncio
async def test_get_positions_with_search(
    client_with_user: AsyncClient,
    db_session: AsyncSession,
    setup_test_profile: Profile,
    setup_test_positions: list[Position]
) -> None:
    """Test tìm kiếm positions theo tên."""
    response = await client_with_user.get(f"{BASE_URL}/?search=Giám đốc")
    assert response.status_code == status.HTTP_200_OK

    json_response = response.json()
    assert json_response["code"] == "200"
    assert json_response["metadata"]["total_items"] >= 1

    # Kiểm tra kết quả tìm kiếm có chứa "Giám đốc"
    items = json_response["data"]
    found_director = any("Giám đốc" in item["name"] for item in items)
    assert found_director


@pytest.mark.asyncio
async def test_get_positions_empty_search(
    client_with_user: AsyncClient,
    db_session: AsyncSession,
    setup_test_profile: Profile,
    setup_test_positions: list[Position]
) -> None:
    """Test tìm kiếm positions với từ khóa không tồn tại."""
    response = await client_with_user.get(f"{BASE_URL}/?name=NonExistentPosition")
    assert response.status_code == status.HTTP_200_OK

    json_response = response.json()
    assert json_response["code"] == "200"
    assert json_response["metadata"]["total_items"] == 0
    assert len(json_response["data"]) == 0


@pytest.mark.asyncio
async def test_get_positions_invalid_pagination(
    client_with_user: AsyncClient,
    db_session: AsyncSession,
    setup_test_profile: Profile
) -> None:
    """Test pagination với parameters không hợp lệ."""
    # Test với page âm
    response = await client_with_user.get(f"{BASE_URL}/?page=-1&page_size=10")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    # Test với page_size = 0
    response = await client_with_user.get(f"{BASE_URL}/?page=1&page_size=0")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# Test authentication được handle bởi middleware, không cần test riêng


@pytest.mark.asyncio
async def test_positions_response_structure(
    client_with_user: AsyncClient,
    db_session: AsyncSession,
    setup_test_profile: Profile,
    setup_test_positions: list[Position]
) -> None:
    """Test cấu trúc response của Position API."""
    response = await client_with_user.get(f"{BASE_URL}/")
    assert response.status_code == status.HTTP_200_OK

    json_response = response.json()

    # Kiểm tra cấu trúc response chính
    assert "code" in json_response
    assert "data" in json_response
    assert "message" in json_response
    assert "metadata" in json_response

    # Kiểm tra cấu trúc metadata
    metadata = json_response["metadata"]
    assert "current_page" in metadata
    assert "page_size" in metadata
    assert "total_items" in metadata

    # Kiểm tra cấu trúc từng position item
    if json_response["data"]:
        position_item = json_response["data"][0]
        assert "id" in position_item
        assert "name" in position_item
        assert "identifier" in position_item
        # Schema chỉ trả về id, name, identifier (không có created_at, updated_at)
