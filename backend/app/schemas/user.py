from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """创建用户时接收的数据"""

    username: str = Field(
        min_length=3,
        max_length=50,
        description="用户名",
    )

    real_name: str = Field(
        min_length=1,
        max_length=50,
        description="真实姓名",
    )

    email: str | None = Field(
        default=None,
        max_length=100,
        description="邮箱",
    )

    phone: str | None = Field(
        default=None,
        max_length=20,
        description="联系电话",
    )

    role: str = Field(
        default="reader",
        description="用户角色",
    )


class UserRead(BaseModel):
    """返回给前端的用户数据"""

    id: int
    username: str
    real_name: str
    email: str | None
    phone: str | None
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
