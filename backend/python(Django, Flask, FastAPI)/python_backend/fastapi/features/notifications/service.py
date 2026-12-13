
from datetime import datetime, timezone

from fastapi import HTTPException

from features.mock_data.repository import (
    notifications,
    members,
    generate_id,
)


async def queue_notification(
    member_id: int,
    channel: str,
    message: str,
    subject: str | None = None,
):
    if member_id not in members:
        raise HTTPException(
            status_code=404,
            detail="Member not found",
        )

    notification_id = generate_id("notification")

    notification = {
        "id": notification_id,
        "member_id": member_id,
        "channel": channel,
        "subject": subject,
        "message": message,
        "status": "pending",
        "sent_at": None,
    }

    notifications[notification_id] = notification

    return notification


async def list_notifications(
    member_id: int,
    page: int = 1,
    limit: int = 20,
):
    member_notifications = [
        notification
        for notification in notifications.values()
        if notification["member_id"] == member_id
    ]

    member_notifications.sort(
        key=lambda item: item["id"],
        reverse=True,
    )

    total = len(member_notifications)
    start = (page - 1) * limit
    end = start + limit

    total_pages = (total + limit - 1) // limit

    return {
        "data": member_notifications[start:end],
        "meta": {
            "page": page,
            "limit": limit,
            "total": total,
            "totalPages": total_pages,
        },
    }


async def send_notification(
    member_id: int,
    channel: str,
    message: str,
    subject: str | None = None,
):
    return await queue_notification(
        member_id=member_id,
        channel=channel,
        message=message,
        subject=subject,
    )


async def send_email_notification(
    member_id: int,
    subject: str,
    message: str,
):
    return await queue_notification(
        member_id=member_id,
        channel="email",
        subject=subject,
        message=message,
    )


async def send_sms_notification(
    member_id: int,
    message: str,
):
    return await queue_notification(
        member_id=member_id,
        channel="sms",
        message=message,
    )
