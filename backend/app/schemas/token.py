from pydantic import BaseModel


class Token(BaseModel):
    """登录成功后返回给前端的数据"""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenPayload(BaseModel):
    """从 JWT 解出来的载荷，只在后端内部使用"""

    sub: str
    exp: int
    type: str = "access"
