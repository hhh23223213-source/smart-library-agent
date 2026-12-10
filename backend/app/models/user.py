from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class User(Base):
    # 对应 MySQL 的 users 表
    __tablename__ = "users"

    # 用户 ID，主键，自增长
    id:Mapped[int]=mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # 用户名，唯一
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False,
    )

    # 真实姓名
    real_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    # 邮箱
    email: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    # 电话
    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    #哈希密码
    password_hash:Mapped[str]=mapped_column(
        String(255),
        nullable=False,
    )

    # 用户角色：reader / admin
    role: Mapped[str] = mapped_column(
        String(20),
        default="reader",
        nullable=False,
    )

    # 账户是否启用
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )

