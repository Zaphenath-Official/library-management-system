
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    token: str
    member_id: int = Field(alias="memberId")
    role: str

    model_config = {
        "populate_by_name": True
    }