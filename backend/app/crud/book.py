from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.models import Book, BookCopy
from app.schemas.book import BookCreate, BookListItem, BookUpdate


def create_book(db: Session, data: BookCreate) -> Book:
    """建书目，同时按 copy_count 生成实体副本（条码 = ISBN + 序号）。"""
    book = Book(**data.model_dump(exclude={"copy_count"}))  #pydantic校验入参，数据库五copy_count需要排除
    db.add(book)
    db.flush()  # 拿到 book.id，但还没提交事务

    for index in range(data.copy_count):
        db.add(
            BookCopy(
                book_id=book.id,
                barcode=f"{book.isbn}-{index + 1:03d}",
                status="available",
            )
        )

    db.commit()
    db.refresh(book)
    return book


def search_books(
    db: Session,
    keyword: str | None = None,
    category_id: int | None = None,
    only_available: bool = False,
    skip: int = 0,
    limit: int = 20,
) -> list[BookListItem]:
    total = func.count(BookCopy.id).label("total_copies")
    available = func.sum(case((BookCopy.status == "available", 1), else_=0)).label(
        "available_copies"
    )

    stmt = (
        select(Book, total, available)
        .outerjoin(BookCopy, BookCopy.book_id == Book.id)
        .group_by(Book.id)
        .order_by(Book.id.desc())
    )

    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(
            or_(Book.title.like(like), Book.author.like(like), Book.isbn.like(like))
        )

    if category_id is not None:
        stmt = stmt.where(Book.category_id == category_id)

    if only_available:
        # 用 HAVING 过滤聚合结果，执行group_by和聚合函数后运行，where不能使用聚合函数
        stmt = stmt.having(available > 0)

    rows = db.execute(stmt.offset(skip).limit(limit)).all()

    items: list[BookListItem] = []
    for book, total_copies, available_copies in rows:
        item = BookListItem.model_validate(book)
        item.total_copies = int(total_copies or 0)
        item.available_copies = int(available_copies or 0)
        items.append(item)

    return items


def get_book(db: Session, book_id: int) -> Book | None:
    return db.get(Book, book_id)


def get_book_by_isbn(db: Session, isbn: str) -> Book | None:
    return db.scalar(select(Book).where(Book.isbn == isbn))


def get_copies(db: Session, book_id: int) -> list[BookCopy]:
    return db.scalars(
            select(BookCopy).where(BookCopy.book_id == book_id).order_by(BookCopy.id)
        ).all()
    


def count_borrowed_copies(db: Session, book_id: int) -> int:
    return int(
        db.scalar(
            select(func.count(BookCopy.id)).where(
                BookCopy.book_id == book_id,
                BookCopy.status == "borrowed",
            )
        )
        or 0
    )


def update_book(db: Session, book: Book, data: BookUpdate) -> Book:
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(book, key, value)

    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book: Book) -> None:
    # cascade 会连带删掉副本
    db.delete(book)
    db.commit()