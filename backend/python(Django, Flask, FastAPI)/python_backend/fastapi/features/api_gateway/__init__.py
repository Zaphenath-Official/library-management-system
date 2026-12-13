
from .books import router as books_router
from .members import router as members_router
from .loans import router as loans_router
from .auth import router as auth_router
from .payments import router as payments_router
from .external import router as external_router
from .ai import router as ai_router
from .notifications import router as notifications_router

__all__ = [
    "books_router",
    "members_router",
    "loans_router",
    "auth_router",
    "payments_router",
    "external_router",
    "ai_router",
    "notifications_router",
]
