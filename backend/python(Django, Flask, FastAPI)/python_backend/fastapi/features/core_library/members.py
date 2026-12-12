from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..database.models import Member



async def get_members(
    page: int,
    limit: int,
    db: AsyncSession
):
    query = select(Member)

    total = await db.scalar(
        select(func.count()).select_from(Member)
    )

    query = query.order_by(Member.id.asc())
    query = query.offset((page - 1) * limit).limit(limit)

    result = await db.execute(query)

    return {
        "data": result.scalars().all(),
        "meta": {
            "page": page,
            "limit": limit,
            "total": total or 0
        }
    }


async def register_member(
    member_data: dict,
    db: AsyncSession
):
    member = Member(**member_data)

    db.add(member)
    await db.commit()
    await db.refresh(member)

    return member


async def get_member(
    member_id: int,
    db: AsyncSession
):
    return await db.get(Member, member_id)


async def get_member_by_id(
    member_id: int,
    db: AsyncSession
):
    return await db.get(Member, member_id)


async def update_member(
    member_id: int,
    member_data: dict,
    db: AsyncSession
):
    member = await db.get(Member, member_id)

    if member is None:
        return None

    for field, value in member_data.items():
        if value is not None or field == "phone":
            setattr(member, field, value)

    await db.commit()
    await db.refresh(member)

    return member


async def deactivate_member(
    member_id: int,
    db: AsyncSession
):
    member = await db.get(Member, member_id)

    if member is None:
        return None

    member.is_active = False

    await db.commit()
    await db.refresh(member)

    return member


async def check_member_active(
    member_id: int,
    db: AsyncSession
):
    member = await db.get(Member, member_id)

    return member is not None and member.is_active