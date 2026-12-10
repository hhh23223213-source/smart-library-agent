from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.crud import category as category_crud
from app.db.session import get_db
from app.models import User
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["图书分类"])


@router.get("", response_model=list[CategoryRead])
def list_categories(db: Session = Depends(get_db)):
    """公共字典数据，不需要登录即可读取"""
    return category_crud.get_categories(db)


@router.post("", response_model=CategoryRead, status_code=201)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    if category_crud.get_category_by_name(db, data.name) is not None:
        raise HTTPException(status_code=409, detail="分类名称已存在")

    try:
        return category_crud.create_category(db, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="分类名称已存在")


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int,
    data: CategoryUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    category = category_crud.get_category(db, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="分类不存在")

    try:
        return category_crud.update_category(db, category, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="分类名称已存在")


@router.delete("/{category_id}", status_code=204)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_current_admin),
):
    category = category_crud.get_category(db, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="分类不存在")

    try:
        category_crud.delete_category(db, category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="该分类下还有图书，不能删除")