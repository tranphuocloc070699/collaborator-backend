from datetime import date

from app.lang import trans
from pydantic import BaseModel, ConfigDict, Field


class SearchCriteria(BaseModel):
    id: int | None = Field(default=None, title=trans("id"))
    # full_name: str | None = Field(
    #     title=trans('full_name')
    # )
    pen_name: str | None = Field(default=None, title=trans("pen_name"))
    fields: str | None = Field(default=None, title=trans("fields"))
    contents: str | None = Field(default=None, title=trans("contents"))
    care_modes: str | None = Field(default=None, title=trans("care_modes"))
    phone: str | None = Field(default=None, title=trans("phone"))
    department_id: int | None = Field(default=None, title=trans("department_id"))
    title: str | None = Field(default=None, title=trans("title"))
    identification_card: str | None = Field(default=None, title=trans("identification_card"))
    workplace: str | None = Field(default=None, title=trans("workplace"))
    tax: str | None = Field(default=None, title=trans("tax"))
    gender: int | None = Field(default=None, title=trans("gender"))
    birth_day: date | None = Field(default=None, title=trans("birth_day"))
    email: str | None = Field(default=None, title=trans("email"))
    address: str | None = Field(default=None, title=trans("address"))
    bank_branch: str | None = Field(default=None, title=trans("bank_branch"))
    bank_account: str | None = Field(default=None, title=trans("bank_account"))
    collaborator_position: str | None = Field(default=None, title=trans("collaborator_position"))

    model_config = ConfigDict(from_attributes=True)


class ByUserId(BaseModel):
    user_id: int
