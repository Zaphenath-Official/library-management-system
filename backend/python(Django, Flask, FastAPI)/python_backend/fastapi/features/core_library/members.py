
from features.mock_data.repository import (
    members,
    generate_id,
    password_credentials,
    member_roles,
)
from features.auth.security import hash_password


def _check_duplicate_member(
    reg_no: str | None = None,
    email: str | None = None,
    exclude_id: int | None = None,
):
    for member in members.values():
        if member["id"] == exclude_id:
            continue

        if reg_no is not None and member["reg_no"] == reg_no:
            raise ValueError("Registration number already exists")

        if email is not None and member["email"] == email:
            raise ValueError("Email already exists")


async def get_members(page: int, limit: int):
    results = sorted(
        members.values(),
        key=lambda member: member["id"],
    )

    total = len(results)
    start = (page - 1) * limit

    return {
        "data": results[start:start + limit],
        "meta": {
            "page": page,
            "limit": limit,
            "total": total,
        },
    }


async def register_member(member_data: dict):
    _check_duplicate_member(
        reg_no=member_data["reg_no"],
        email=member_data["email"],
    )

    member_id = generate_id("member")

    member = {
        "id": member_id,
        "reg_no": member_data["reg_no"],
        "full_name": member_data["full_name"],
        "email": str(member_data["email"]),
        "phone": member_data.get("phone"),
        "member_type": member_data.get("member_type", "student"),
        "is_active": True,
    }

    password = member_data.get("password")

    if password:
        password_credentials[member_id] = hash_password(password)

    member_roles[member_id] = "member"

    members[member_id] = member
    return member


async def get_member(member_id: int):
    return members.get(member_id)


async def get_member_by_id(member_id: int):
    return members.get(member_id)


async def get_member_by_email(email: str):
    for member in members.values():
        if member["email"].lower() == email.lower():
            return member

    return None


async def update_member(member_id: int, member_data: dict):
    member = members.get(member_id)

    if member is None:
        return None

    updates = {
        key: value
        for key, value in member_data.items()
        if value is not None or key == "phone"
    }

    _check_duplicate_member(
        reg_no=updates.get("reg_no"),
        email=str(updates["email"]) if "email" in updates else None,
        exclude_id=member_id,
    )

    member.update(updates)

    if "email" in member:
        member["email"] = str(member["email"])

    return member


async def deactivate_member(member_id: int):
    member = members.get(member_id)

    if member is None:
        return None

    member["is_active"] = False
    return member


async def check_member_active(member_id: int):
    member = members.get(member_id)
    return member is not None and member["is_active"]
