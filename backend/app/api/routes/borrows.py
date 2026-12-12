from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.crud import book as book_crud
from app.crud import borrow as borrow_crud
from app.crud import activity as activity_crud
from app.db.session import get_db
from app.models import User
from app.schemas.borrow import BorrowCreate, BorrowRead,BorrowListItem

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

    activity_crud.log_activity(db, current_user.id, "borrow", f"借阅 book_id={data.book_id}")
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

    activity_crud.log_activity(db, current_user.id, "return", f"归还 borrow_id={borrow_id}")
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


@router.get("/me", response_model=list[BorrowListItem])
def my_borrows(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """读者查看自己的借阅记录（数据隔离：只按当前用户过滤）"""
    return borrow_crud.list_borrows(db, user_id=current_user.id)


@router.get("", response_model=list[BorrowListItem])
def all_borrows(
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    """管理员查看全部借阅记录"""
    return borrow_crud.list_borrows(db)
