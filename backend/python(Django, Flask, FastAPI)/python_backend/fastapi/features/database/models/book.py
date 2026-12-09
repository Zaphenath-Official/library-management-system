from sqlalchemy import String, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    isbn: Mapped[str | None] = mapped_column(
        String(20),
        unique=True,
        nullable=True
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    publisher: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    published_year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    category_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    total_copies: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False
    )

    available_copies: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False
    )