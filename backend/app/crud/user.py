from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models import User
from app.schemas.user import UserCreate,UserRegister
from app.core.security import hash_password


def create_user(db: Session, user_in: UserCreate | UserRegister):
    """创建用户：明文密码只在这里出现一次，随后被 argon2 哈希替代。"""
    data = user_in.model_dump(exclude={"password"})
    user = User(**data, password_hash=hash_password(user_in.password))

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise

    db.refresh(user)
    return user


def get_user_by_id(db: Session, user_id: int):
    """根据 ID 查询用户"""
    return db.get(User, user_id)


def get_user_by_username(db: Session, username: str):
    """根据用户名查询用户"""
    statement = select(User).where(
        User.username == username
    )
    return db.scalar(statement)


def get_user_list(
    db: Session,
    skip: int = 0,
    limit: int = 20,
):
    """查询用户列表"""

    statement = (
        select(User)
        .order_by(User.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()
