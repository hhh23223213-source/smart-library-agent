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


@router.post("/{borrow_id}/return", response_model=BorrowRead)
def return_borrow(
    borrow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrow = borrow_crud.get_borrow(db, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借阅记录不存在")
    if borrow.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权操作他人借阅记录")
    if borrow.status == "returned":
        raise HTTPException(status_code=409, detail="该记录已归还")
    return borrow_crud.return_book(db, borrow)


@router.post("/{borrow_id}/renew", response_model=BorrowRead)
def renew_borrow(
    borrow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrow = borrow_crud.get_borrow(db, borrow_id)
    if borrow is None:
        raise HTTPException(status_code=404, detail="借阅记录不存在")
    if borrow.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权操作他人借阅记录")
    if borrow.status == "returned":
        raise HTTPException(status_code=409, detail="该记录已归还，不能续借")
    if borrow.renew_count >= borrow_crud.MAX_RENEW_COUNT:
        raise HTTPException(status_code=400, detail="已达续借上限")
    return borrow_crud.renew_book(db, borrow)

