from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.crud import book as book_crud
from app.crud import category as category_crud
from app.crud import activity as activity_crud
from app.db.session import get_db
from app.models import User
from app.schemas.book import (
    BookCopyRead,
    BookCreate,
    BookListItem,
    BookRead,
    BookUpdate,
)

router = APIRouter(prefix="/books", tags=["图书管理"])


@router.get("", response_model=list[BookListItem])
def list_books(
    keyword: str | None = Query(default=None, description="书名/作者/ISBN 模糊搜索"),
    category_id: int | None = Query(default=None),
    only_available: bool = Query(default=False, description="只看有可借副本的书"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    activity_crud.log_activity(db,None,"search",keyword)
    """书目检索：搜索 + 分类筛选 + 库存过滤 + 分页，一次查完。"""
    return book_crud.search_books(
        db,
        keyword=keyword,
        category_id=category_id,
        only_available=only_available,
        skip=skip,
        limit=limit,
    )


@router.post("", response_model=BookRead, status_code=201)
def create_book(
    data: BookCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    if book_crud.get_book_by_isbn(db, data.isbn) is not None:
        raise HTTPException(status_code=409, detail="ISBN 已存在")

    if data.category_id is not None and category_crud.get_category(db, data.category_id) is None:
        raise HTTPException(status_code=400, detail="分类不存在")

    try:
        return book_crud.create_book(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="ISBN 或条码重复")


@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = book_crud.get_book(db, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="图书不存在")
    return book


@router.get("/{book_id}/copies", response_model=list[BookCopyRead])
def get_book_copies(book_id: int, db: Session = Depends(get_db)):
    """库存明细：每一本实体书的状态"""
    if book_crud.get_book(db, book_id) is None:
        raise HTTPException(status_code=404, detail="图书不存在")
    return book_crud.get_copies(db, book_id)


@router.patch("/{book_id}", response_model=BookRead)
def update_book(
    book_id: int,
    data: BookUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    book = book_crud.get_book(db, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="图书不存在")

    if data.category_id is not None and category_crud.get_category(db, data.category_id) is None:
        raise HTTPException(status_code=400, detail="分类不存在")

    return book_crud.update_book(db, book, data)


@router.delete("/{book_id}", status_code=204)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    book = book_crud.get_book(db, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="图书不存在")

    if book_crud.count_borrowed_copies(db, book_id) > 0:
        raise HTTPException(status_code=409, detail="还有副本处于借出状态，不能删除")

    book_crud.delete_book(db, book)