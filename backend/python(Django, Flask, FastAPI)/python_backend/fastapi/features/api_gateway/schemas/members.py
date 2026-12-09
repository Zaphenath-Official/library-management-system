from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, EmailStr, SecretStr


class MemberInput(BaseModel):
    reg_no: str = Field(..., max_length=30, alias="regNo")
    full_name: str = Field(..., max_length=150, alias="fullName")
    email: EmailStr
    phone: str | None = None
    member_type: Literal["student", "staff"] = Field(
        default="student",
        alias="memberType"
    )
    password: SecretStr | None = None

    model_config = ConfigDict(populate_by_name=True)


class MemberPatch(BaseModel):
    full_name: str | None = Field(default=None, alias="fullName")
    email: EmailStr | None = None
    phone: str | None = None

    model_config = ConfigDict(populate_by_name=True)


class MemberResponse(BaseModel):
    id: int
    reg_no: str = Field(alias="regNo")
    full_name: str = Field(alias="fullName")
    email: EmailStr
    phone: str | None = None
    member_type: Literal["student", "staff"] = Field(alias="memberType")
    is_active: bool = Field(alias="isActive")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class PageMeta(BaseModel):
    page: int
    limit: int
    total: int


class MemberList(BaseModel):
    data: list[MemberResponse]
    meta: PageMeta