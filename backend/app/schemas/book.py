from pydantic import BaseModel, ConfigDict, Field


class BookCreate(BaseModel):
    isbn: str = Field(min_length=3, max_length=20)
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    publisher: str | None = Field(default=None, max_length=100)
    category_id: int | None = None
    description: str | None = Field(default=None, max_length=500)
    copy_count: int = Field(
        default=1, ge=1, le=50, description="入库时一次性生成的实体副本数量"
    )


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    author: str | None = Field(default=None, min_length=1, max_length=100)
    publisher: str | None = Field(default=None, max_length=100)
    category_id: int | None = None
    description: str | None = Field(default=None, max_length=500)


class BookRead(BaseModel):
    id: int
    isbn: str
    title: str
    author: str
    publisher: str | None
    category_id: int | None
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class BookListItem(BookRead):
    """列表比详情多两个库存数字，由聚合查询算出"""

    total_copies: int = 0
    available_copies: int = 0


class BookCopyRead(BaseModel):
    id: int
    book_id: int
    barcode: str
    status: str

    model_config = ConfigDict(from_attributes=True)