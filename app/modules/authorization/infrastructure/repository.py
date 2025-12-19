from __future__ import annotations

from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.authorization.domain.models import ProfileRole, Role


class AuthorizationRepository:
    """Repository truy xuất role/permission cho context phân quyền."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_roles_with_permissions(self, profile_id: int) -> list[Role]:
        stmt = (
            select(Role)
            .join(ProfileRole, ProfileRole.role_id == Role.id)
            .options(selectinload(Role.permissions))
            .where(ProfileRole.profile_id == profile_id)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_roles_by_codes(self, codes: Iterable[str]) -> list[Role]:
        stmt = select(Role).options(selectinload(Role.permissions)).where(
            Role.code.in_(list(codes))
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_default_role(self, code: str) -> Role | None:
        stmt = (
            select(Role)
            .options(selectinload(Role.permissions))
            .where(Role.code == code)
        )
        result = await self._session.execute(stmt)
        return result.scalars().unique().one_or_none()

    async def get_profile_role_codes(self, profile_id: int) -> list[str]:
        stmt = select(ProfileRole.role_id).where(ProfileRole.profile_id == profile_id)
        result = await self._session.execute(stmt)
        role_ids = [row[0] for row in result.all()]
        if not role_ids:
            return []

        stmt_roles = select(Role.code).where(Role.id.in_(role_ids))
        result_roles = await self._session.execute(stmt_roles)
        return [row[0] for row in result_roles]

