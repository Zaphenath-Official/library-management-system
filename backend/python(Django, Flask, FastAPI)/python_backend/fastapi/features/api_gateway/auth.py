
from fastapi import APIRouter, HTTPException, status

from features.api_gateway.schemas.auth import (
    LoginRequest,
    LoginResponse,
)
from features.core_library.members import get_member_by_email
from features.mock_data.repository import (
    password_credentials,
    member_roles,
)
from features.auth.security import (
    verify_password,
    create_access_token,
)


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/login",
    response_model=LoginResponse,
    operation_id="login",
)
async def login(credentials: LoginRequest):
    member = await get_member_by_email(str(credentials.email))

    if member is None or not member["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    stored_hash = password_credentials.get(member["id"])

    if stored_hash is None or not verify_password(
        credentials.password,
        stored_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    role = member_roles.get(member["id"], "member")

    token = create_access_token(
        member_id=member["id"],
        role=role,
    )

    return {
        "token": token,
        "memberId": member["id"],
        "role": role,
    }
