
"""
NOTIFICATIONS FEATURE INTERFACE

EXPOSES:
- list_notifications
- send_notification
- send_email_notification
- send_sms_notification

REQUIRES:
- Temporary mock notifications repository
- Members repository
- Notification ID generation

NOTES:
- Notifications are stored in temporary mock memory.
- Email and SMS delivery are simulated through queue records.
- No real emails or SMS messages are sent.
- Members can view only their own notifications.
- Notification creation is restricted to librarians.
"""

NOTIFICATIONS_EXPOSES = [
    "list_notifications",
    "send_notification",
    "send_email_notification",
    "send_sms_notification",
]

NOTIFICATIONS_REQUIRES = [
    "notifications",
    "members",
    "generate_id",
]
