
from fastapi import APIRouter, Depends, HTTPException

from features.api_gateway.dependencies import (
    get_current_user,
    require_roles,
)

from features.core_library import (
    get_members,
    register_member,
    get_member,
    update_member,
    deactivate_member,
)

from features.api_gateway.schemas.members import (
    MemberInput,
    MemberPatch,
    MemberResponse,
    MemberList,
)


router = APIRouter(prefix="/members", tags=["Members"])


@router.get(
    "",
    response_model=MemberList,
    operation_id="listMembers",
)
async def list_members(
    page: int = 1,
    limit: int = 20,
    current_user: dict = Depends(require_roles("librarian")),
):
    if page < 1 or limit < 1:
        raise HTTPException(
            status_code=400,
            detail="Page and limit must be positive",
        )

    return await get_members(page, limit)


@router.post(
    "",
    response_model=MemberResponse,
    status_code=201,
    operation_id="registerMember",
)
async def create_member(member_data: MemberInput):
    data = member_data.model_dump(by_alias=False)

    if data.get("password") is not None:
        data["password"] = data["password"].get_secret_value()

    try:
        return await register_member(data)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))


@router.get(
    "/{memberId}",
    response_model=MemberResponse,
    operation_id="getMember",
)
async def retrieve_member(
    memberId: int,
    current_user: dict = Depends(get_current_user),
):
    if (
        current_user["memberId"] != memberId
        and current_user["role"] != "librarian"
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only access your own member record",
        )

    member = await get_member(memberId)

    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    return member


@router.patch(
    "/{memberId}",
    response_model=MemberResponse,
    operation_id="updateMember",
)
async def edit_member(
    memberId: int,
    member_data: MemberPatch,
    current_user: dict = Depends(get_current_user),
):
    if (
        current_user["memberId"] != memberId
        and current_user["role"] != "librarian"
    ):
        raise HTTPException(
            status_code=403,
            detail="You can only update your own member record",
        )

    member = await update_member(
        memberId,
        member_data.model_dump(exclude_unset=True),
    )

    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    return member


@router.post(
    "/{memberId}/deactivate",
    response_model=MemberResponse,
    operation_id="deactivateMember",
)
async def deactivate_member_endpoint(
    memberId: int,
    current_user: dict = Depends(require_roles("librarian")),
):
    member = await deactivate_member(memberId)

    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    return member
