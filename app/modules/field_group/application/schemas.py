from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CollaborativeField(BaseModel):
    id: int
    field: str

    model_config = ConfigDict(from_attributes=True)


class FieldGroupBase(BaseModel):
    name: str = Field(default=None, title="Tên lĩnh vực", max_length=128)

    model_config = ConfigDict(from_attributes=True)


class FieldGroupIn(FieldGroupBase):
    pass


class FieldGroupOut(FieldGroupBase):
    id: int
    # fields: list[CollaborativeField] = Field(default_factory=list)  # Tạm thời comment để tránh MissingGreenlet
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class FieldGroupUpdatedOut(FieldGroupBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class FieldGroupUpdate(FieldGroupBase):
    pass


class SearchCriteria(BaseModel):
    name: str | None = None
