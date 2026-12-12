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
