from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class BorrowRecord(Base):
    __tablename__ = "borrow_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # 谁借的（RESTRICT：用户不能在有借阅记录时被直接删除）
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    # 借的哪一本实体书（精确到副本）
    book_copy_id: Mapped[int] = mapped_column(
        ForeignKey("book_copies.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    borrow_date: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    # 应还时间：由借书逻辑计算（borrow_date + 借阅天数），这里没有默认值
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # 实际归还时间：NULL 表示还没还
    return_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    status: Mapped[str] = mapped_column(
        String(20), default="borrowed", nullable=False
    )

    renew_count: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
