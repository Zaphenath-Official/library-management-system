from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from features.database.connection import get_db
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
    operation_id="listMembers"
)
async def list_members(
    page: int = 1,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    if page < 1 or limit < 1:
        raise HTTPException(
            status_code=400,
            detail="Page and limit must be positive"
        )

    return await get_members(page, limit, db)


@router.post(
    "",
    response_model=MemberResponse,
    status_code=201,
    operation_id="registerMember"
)
async def create_member(
    member_data: MemberInput,
    db: AsyncSession = Depends(get_db)
):
    data = member_data.model_dump(
        exclude={"password"},
        by_alias=False
    )

    try:
        return await register_member(data, db)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Member with this registration number or email already exists"
        )


@router.get(
    "/{memberId}",
    response_model=MemberResponse,
    operation_id="getMember"
)
async def retrieve_member(
    memberId: int,
    db: AsyncSession = Depends(get_db)
):
    member = await get_member(memberId, db)

    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    return member


@router.patch(
    "/{memberId}",
    response_model=MemberResponse,
    operation_id="updateMember"
)
async def edit_member(
    memberId: int,
    member_data: MemberPatch,
    db: AsyncSession = Depends(get_db)
):
    member = await update_member(
        memberId,
        member_data.model_dump(exclude_unset=True),
        db
    )

    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    return member


@router.post(
    "/{memberId}/deactivate",
    response_model=MemberResponse,
    operation_id="deactivateMember"
)
async def deactivate_member_endpoint(
    memberId: int,
    db: AsyncSession = Depends(get_db)
):
    member = await deactivate_member(memberId, db)

    if member is None:
        raise HTTPException(status_code=404, detail="Member not found")

    return member