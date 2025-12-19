from pydantic import BaseModel, ConfigDict, Field


class PositionBase(BaseModel):
    id: int = Field(
        title="Mã Chức Vụ",
    )
    name: str = Field(title="Tên Chức Vụ")
    identifier: str = Field(default=None, title="Mã Định Danh Chức Vụ")

    model_config = ConfigDict(from_attributes=True)


class SearchCriteria(BaseModel):
    name: str | None = None
