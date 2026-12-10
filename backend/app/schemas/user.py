from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal


class UserRegister(BaseModel):
    """注册接口的输入。故意不含 role：角色必须由后端决定，不能让前端自己申明。"""

    username: str = Field(
        min_length=3,
        max_length=50,
        # pattern=r"^[a-zA-Z0-9_]+$",
        description="用户名",
    )

    password: str = Field(
        min_length=6,
        max_length=72,
        description="密码",
    )

    real_name: str = Field(min_length=1, max_length=50, description="真实姓名")

    email: str | None = Field(default=None, max_length=100, description="邮箱")

    phone: str | None = Field(default=None, max_length=20, description="联系电话")


class UserCreate(UserRegister):
    """管理员后台创建用户，比注册多一个 role。"""

    role: Literal["reader", "admin"] = "reader"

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
