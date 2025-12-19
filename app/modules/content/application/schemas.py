from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CollaborativeContentBase(BaseModel):
    content: str = Field(default=None, title="Nội dung cộng tác", max_length=128)

    model_config = ConfigDict(from_attributes=True)


class CollaborativeContentIn(CollaborativeContentBase):
    pass


class CollaborativeContentOut(CollaborativeContentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class CollaborativeContentUpdate(CollaborativeContentBase):
    pass


class SearchCriteria(BaseModel):
    content: str | None = None
    exclude_from_collaborator_id: int | None = None
