
from fastapi import APIRouter, Depends, Query, HTTPException, status

from features.api_gateway.dependencies import (
    get_current_user,
    require_roles,
)
from features.api_gateway.schemas.notifications import (
    NotificationInput,
    EmailNotificationInput,
    SmsNotificationInput,
    NotificationResponse,
    NotificationList,
)
from features.notifications.service import (
    list_notifications,
    send_notification,
    send_email_notification,
    send_sms_notification,
)


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
    dependencies=[Depends(get_current_user)],
)


@router.get(
    "",
    response_model=NotificationList,
    operation_id="listNotifications",
)
async def get_notifications(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
):
    return await list_notifications(
        member_id=current_user["memberId"],
        page=page,
        limit=limit,
    )


@router.post(
    "",
    response_model=NotificationResponse,
    status_code=status.HTTP_201_CREATED,
    operation_id="sendNotification",
)
async def create_notification(
    request: NotificationInput,
    current_user: dict = Depends(require_roles("librarian")),
):
    return await send_notification(
        member_id=request.member_id,
        channel=request.channel,
        message=request.message,
        subject=request.subject,
    )


@router.post(
    "/email",
    response_model=NotificationResponse,
    status_code=status.HTTP_202_ACCEPTED,
    operation_id="sendEmailNotification",
)
async def create_email_notification(
    request: EmailNotificationInput,
    current_user: dict = Depends(require_roles("librarian")),
):
    return await send_email_notification(
        member_id=request.member_id,
        subject=request.subject,
        message=request.message,
    )


@router.post(
    "/sms",
    response_model=NotificationResponse,
    status_code=status.HTTP_202_ACCEPTED,
    operation_id="sendSmsNotification",
)
async def create_sms_notification(
    request: SmsNotificationInput,
    current_user: dict = Depends(require_roles("librarian")),
):
    return await send_sms_notification(
        member_id=request.member_id,
        message=request.message,
    )
