import asyncio

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from features.database.models import Base
from features.core_library import (
    create_book,
    get_book,
    get_books,
    patch_book,
    delete_book,
)


async def test_books():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")

    Session = async_sessionmaker(
        engine,
        expire_on_commit=False
    )

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with Session() as db:
        book = await create_book(
            {
                "title": "Test Library Book",
                "total_copies": 5
            },
            db
        )

        print("CREATE:", book.title, book.available_copies)

        found = await get_book(book.id, db)
        print("GET:", found.title)

        results = await get_books(
            None, None, 1, 20, "title", db
        )
        print("LIST:", results["meta"]["total"])

        updated = await patch_book(
            book.id,
            {"description": "Test description"},
            db
        )
        print("PATCH:", updated.description)

        deleted = await delete_book(book.id, db)
        print("DELETE:", deleted)

    await engine.dispose()


asyncio.run(test_books())