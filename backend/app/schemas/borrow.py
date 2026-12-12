from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BorrowCreate(BaseModel):
    """借书请求：只传 book_id，副本由后端自动挑"""
    book_id: int


class BorrowRead(BaseModel):
    id: int
    user_id: int
    book_copy_id: int
    borrow_date: datetime
    due_date: datetime
    return_date: datetime | None
    status: str
    renew_count: int

    model_config = ConfigDict(from_attributes=True)


class BorrowListItem(BorrowRead):
    """列表比详情多三列联表查出的展示字段"""
    book_title: str | None = None
    barcode: str | None = None
    username: str | None = None
