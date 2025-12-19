from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CareModeBase(BaseModel):
    mode: str = Field(default=None, title="Chế độ chăm sóc", max_length=128)

    # index: int
    model_config = ConfigDict(from_attributes=True)


class CareModeIn(CareModeBase):
    index: int | None = None


class CareModeOut(CareModeBase):
    id: int
    index: int | None = None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class CareModeUpdate(CareModeBase):
    index: int | None = None


class SearchCriteria(BaseModel):
    mode: str | None = None
    exclude_from_collaborator_id: int | None = None


class CareModeListUpdate(BaseModel):
    care_mode_list: list[CareModeUpdate]
