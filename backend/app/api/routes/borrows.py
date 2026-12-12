from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.crud import book as book_crud
from app.crud import borrow as borrow_crud
from app.db.session import get_db
from app.models import User
from app.schemas.borrow import BorrowCreate, BorrowRead

router = APIRouter(prefix="/borrow-records", tags=["借阅管理"])


@router.post("", response_model=BorrowRead, status_code=201)
def create_borrow(
    data: BorrowCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """借书：任意登录用户都可借（不需要管理员）"""
    if book_crud.get_book(db, data.book_id) is None:
        raise HTTPException(status_code=404, detail="图书不存在")

    if borrow_crud.count_active_borrows(db, current_user.id) >= borrow_crud.MAX_ACTIVE_BORROWS:
        raise HTTPException(status_code=400, detail="已达借阅上限")

    borrow = borrow_crud.borrow_book(db, current_user.id, data.book_id)
    if borrow is None:
        raise HTTPException(status_code=409, detail="该书暂无可借副本")

    return borrow
