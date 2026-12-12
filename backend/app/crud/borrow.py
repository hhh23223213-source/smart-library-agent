from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import BookCopy, BorrowRecord

BORROW_DAYS = 30          # 借阅期限 30 天
MAX_ACTIVE_BORROWS = 5    # 每人最多同时借 5 本
MAX_RENEW_COUNT = 1       # 最多续借 1 次（增量 3 用）


def count_active_borrows(db: Session, user_id: int) -> int:
    """统计某用户当前未归还的借阅数量"""
    return int(
        db.scalar(
            select(func.count(BorrowRecord.id)).where(
                BorrowRecord.user_id == user_id,
                BorrowRecord.status == "borrowed",
            )
        )
        or 0
    )


def borrow_book(db: Session, user_id: int, book_id: int) -> BorrowRecord | None:
    """借书核心：用行锁挑一个可借副本，建记录 + 改副本状态，同一事务提交。
    返回 None 表示没有可借副本。"""
    # 关键：FOR UPDATE 锁住这一行，防止并发请求同时借走同一个副本
    copy = db.scalar(
        select(BookCopy)
        .where(BookCopy.book_id == book_id, BookCopy.status == "available")
        .order_by(BookCopy.id)
        .limit(1)
        .with_for_update()
    )
    if copy is None:
        return None

    now = datetime.now()
    borrow = BorrowRecord(
        user_id=user_id,
        book_copy_id=copy.id,
        borrow_date=now,
        due_date=now + timedelta(days=BORROW_DAYS),
        status="borrowed",
        renew_count=0,
    )
    copy.status = "borrowed"   # 改副本状态

    db.add(borrow)
    db.commit()                # 借阅记录 + 副本状态 一起提交
    db.refresh(borrow)
    return borrow
