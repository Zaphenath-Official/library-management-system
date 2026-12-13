
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .service import expire_ready_reservations


scheduler = AsyncIOScheduler()


async def process_expired_reservations():
    """Check and process expired mock reservations."""

    try:
        count = await expire_ready_reservations(None)

        if count:
            print(
                f"Expired reservations processed: {count}"
            )

    except Exception as error:
        print(f"Reservation expiry error: {error} - scheduler.py:22")


def start_reservation_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            process_expired_reservations,
            trigger="interval",
            minutes=1,
            id="reservation_expiry",
            replace_existing=True,
            max_instances=1
        )

        scheduler.start()
        print("Reservation expiry scheduler started. - scheduler.py:37")


def stop_reservation_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        print("Reservation expiry scheduler stopped. - scheduler.py:43")
