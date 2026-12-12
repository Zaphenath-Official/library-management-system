from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from features.database.connection import (
    create_tables,
    check_database_connection,
)

from features.core_library.reservations.scheduler import (
    start_reservation_scheduler,
    stop_reservation_scheduler,
)

from features.api_gateway import (
    books_router,
    members_router,
    loans_router,
    fines_router,
    reservations_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()

    start_reservation_scheduler()

    try:
        yield
    finally:
        stop_reservation_scheduler()

app = FastAPI(
    title="Kisii University Library API",
    version="1.0.0",
    lifespan=lifespan,
)


app.include_router(books_router, prefix="/v1")
app.include_router(members_router, prefix="/v1")
app.include_router(loans_router, prefix="/v1")
app.include_router(fines_router, prefix="/v1")
app.include_router(reservations_router, prefix="/v1")

@app.get("/v1/health", tags=["System"])
async def health_check():
    try:
        await check_database_connection()
        return {
            "status": "healthy",
            "database": "connected",
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        )
