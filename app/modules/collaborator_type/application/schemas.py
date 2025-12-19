from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CollaboratorTypeBase(BaseModel):
    type: str = Field(default=None, title="Loại ctv", max_length=128)

    model_config = ConfigDict(from_attributes=True)


class CollaboratorTypeIn(CollaboratorTypeBase):
    pass


class CollaboratorTypeOut(CollaboratorTypeBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class CollaboratorTypeUpdate(CollaboratorTypeBase):
    pass


class SearchCriteria(BaseModel):
    type: str | None = None
