from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.crud import user as user_crud
from app.schemas.user import UserCreate, UserRead


router=APIRouter(
    prefix="/users",
    tags=["用户管理"],
)

@router.post("",response_model=UserRead,status_code=201,)

def create_user(user_in:UserCreate,db:Session=Depends(get_db),):
    try:
        return user_crud.create_user(db,user_in)
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="用户已存在",
        )


@router.get("",response_model=list[UserRead],)

def get_users(
    skip:int=Query(default=0,ge=0),
    limit:int=Query(default=20,ge=1,le=100),
    db:Session=Depends(get_db),
              ):
    """获取用户列表"""
    return user_crud.get_user_list(db,skip=skip,limit=limit)


@router.get("/{user_id}",response_model=UserRead,)

def get_user(
    user_id:int,
    db:Session=Depends(get_db),
):
    """根据 ID 获取用户"""
    user=user_crud.get_user_by_id(db,user_id)
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="用户不存在",
        )
    return user

