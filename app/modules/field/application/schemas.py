from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FieldGroup(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class CollaborativeFieldBase(BaseModel):
    field: str | None = Field(default=None, title="Lĩnh vực cộng tác", max_length=128)
    star: str | None = Field(default=None, title="Đánh giá", max_length=128)

    # field_group_id: int | None
    model_config = ConfigDict(from_attributes=True)


class CollaborativeFieldIn(CollaborativeFieldBase):
    pass


class CollaborativeFieldOut(CollaborativeFieldBase):
    id: int
    # field_group: FieldGroup | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


class CollaborativeFieldUpdate(CollaborativeFieldBase):
    pass


class SearchCriteria(BaseModel):
    field: str | None = None
    exclude_from_collaborator_id: int | None = None
