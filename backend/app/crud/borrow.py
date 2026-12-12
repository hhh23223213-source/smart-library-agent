from datetime import datetime, timedelta
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models import Book, BookCopy, BorrowRecord, User
from app.schemas.borrow import BorrowListItem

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


def get_borrow(db: Session, borrow_id: int) -> BorrowRecord | None:
    return db.get(BorrowRecord, borrow_id)


def return_book(db: Session, borrow: BorrowRecord) -> BorrowRecord:
    """还书：副本改回 available，记录写 return_date。"""
    copy = db.get(BookCopy, borrow.book_copy_id)
    copy.status = "available"
    borrow.return_date = datetime.now()
    borrow.status = "returned"
    db.commit()
    db.refresh(borrow)
    return borrow


def renew_book(db: Session, borrow: BorrowRecord) -> BorrowRecord:
    """续借：due_date 延长一个周期，续借次数 +1。"""
    borrow.due_date = borrow.due_date + timedelta(days=BORROW_DAYS)
    borrow.renew_count += 1
    db.commit()
    db.refresh(borrow)
    return borrow


def list_borrows(
    db: Session,
    user_id: int | None = None,   # 传了就是"只看某人"，不传就是"全部"
    skip: int = 0,
    limit: int = 20,
) -> list:
    stmt = (
        select(BorrowRecord, Book.title, BookCopy.barcode, User.username)
        .join(BookCopy, BorrowRecord.book_copy_id == BookCopy.id)
        .join(Book, BookCopy.book_id == Book.id)
        .join(User, BorrowRecord.user_id == User.id)
        .order_by(BorrowRecord.id.desc())
    )
    if user_id is not None:
        stmt = stmt.where(BorrowRecord.user_id == user_id)

    rows = db.execute(stmt.offset(skip).limit(limit)).all()
    items = []
    for borrow, title, barcode, username in rows:
        item = BorrowListItem.model_validate(borrow)
        item.book_title = title
        item.barcode = barcode
        item.username = username
        items.append(item)
    return items

