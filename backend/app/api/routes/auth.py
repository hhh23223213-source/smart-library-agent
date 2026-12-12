from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.crud.user import create_user, get_user_by_username
from app.crud import activity as activity_crud
from app.db.session import get_db
from app.schemas.user import UserRead, UserRegister

from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.models import User
from app.schemas.token import Token

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    """开放注册：角色固定 reader，返回体不含任何密码字段。"""
    if get_user_by_username(db, user_in.username) is not None:
        raise HTTPException(status_code=409, detail="用户名已存在")

    try:
        return create_user(db, user_in)
    except IntegrityError:
        # 并发下两个请求同时通过了上面的检查，靠唯一索引兜底
        raise HTTPException(status_code=409, detail="用户名已存在")


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """账号密码登录，成功后签发 JWT。"""
    user = get_user_by_username(db, form_data.username)

    if user is None or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用")

    activity_crud.log_activity(db,user.id,"login")  #登录日志
    return Token(
        access_token=create_access_token(user.id),
        expires_in=settings.JWT_EXPIRE_MINUTES,
    )


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_user)):
    """前端用它把 token 换回用户资料，刷新页面后恢复登录态靠这个接口。"""
    return current_user
    
