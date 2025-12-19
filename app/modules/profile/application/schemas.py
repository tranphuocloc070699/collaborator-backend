from typing import Any

from pydantic import BaseModel


class ProfileBase(BaseModel):
    id: int
    user_id: int
    full_name: str
    gender: int | None = None
    pro_dep_pos: Any | None = None
    dep_pos: Any | None = None


class ProfileOut(ProfileBase):
    """Profile response schema for API serialization"""

    @classmethod
    def from_domain(cls, profile: Any) -> "ProfileOut":
        """Convert Profile domain model to ProfileOut schema"""
        return cls(
            id=profile.id,
            user_id=profile.user_id,
            full_name=profile.full_name,
            gender=profile.gender,
            pro_dep_pos=profile.pro_dep_pos,
            dep_pos=profile.dep_pos,
        )


class SearchCriteria(BaseModel):
    full_name: str | None = None
