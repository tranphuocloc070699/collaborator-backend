from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DepartmentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    pro_id: int | None = Field(default=None)

    model_config = ConfigDict(from_attributes=True)


class DepartmentIn(DepartmentBase):
    pass


class DepartmentUpdate(DepartmentBase):
    name: str | None = Field(default=None, max_length=255)


class DepartmentOut(DepartmentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class SearchCriteria(BaseModel):
    name: str | None = Field(default=None, description="Search by department name")


class DepartmentInchargeIn(BaseModel):
    dep_ids: list[int]


class BBTSearchCriteria(BaseModel):
    full_name: str | None = Field(default=None)
