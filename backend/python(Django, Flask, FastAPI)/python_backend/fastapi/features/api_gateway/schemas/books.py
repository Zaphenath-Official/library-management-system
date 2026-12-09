from pydantic import BaseModel, ConfigDict, Field


class BookInput(BaseModel):
    isbn: str | None = Field(default=None, max_length=20)
    title: str = Field(..., max_length=255)
    description: str | None = None
    publisher: str | None = Field(default=None, max_length=150)
    published_year: int | None = Field(default=None, alias="publishedYear")
    category_id: int | None = Field(default=None, alias="categoryId")
    author_ids: list[int] = Field(default_factory=list, alias="authorIds")
    total_copies: int = Field(default=1, ge=0, alias="totalCopies")

    model_config = ConfigDict(populate_by_name=True)


class BookPatch(BaseModel):
    isbn: str | None = Field(default=None, max_length=20)
    title: str | None = Field(default=None, max_length=255)
    description: str | None = None
    publisher: str | None = Field(default=None, max_length=150)
    published_year: int | None = Field(default=None, alias="publishedYear")
    category_id: int | None = Field(default=None, alias="categoryId")
    author_ids: list[int] | None = Field(default=None, alias="authorIds")
    total_copies: int | None = Field(default=None, ge=0, alias="totalCopies")

    model_config = ConfigDict(populate_by_name=True)


class BookResponse(BaseModel):
    id: int
    isbn: str | None = None
    title: str
    description: str | None = None
    publisher: str | None = None
    published_year: int | None = Field(default=None, alias="publishedYear")
    category_id: int | None = Field(default=None, alias="categoryId")
    author_ids: list[int] = Field(default_factory=list, alias="authorIds")
    total_copies: int = Field(alias="totalCopies")
    available_copies: int = Field(alias="availableCopies")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class PageMeta(BaseModel):
    page: int
    limit: int
    total: int


class BookList(BaseModel):
    data: list[BookResponse]
    meta: PageMeta