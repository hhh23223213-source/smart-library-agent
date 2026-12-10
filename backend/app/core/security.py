from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import settings

# 全局单例：内部已选好 argon2 参数，创建开销大，不要每次请求都 new
password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """把明文密码转成 argon2 哈希串（含随机盐），直接存库。"""
    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """用库里的哈希串校验用户输入的明文密码。"""
    return password_hasher.verify(plain_password, hashed_password)


def create_access_token(subject: str | int, expires_minutes: int | None = None) -> str:
    """签发访问令牌。subject 放用户 id，绝不能放密码等敏感信息。"""
    minutes = expires_minutes or settings.JWT_EXPIRE_MINUTES
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": now + timedelta(minutes=minutes),
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict:
    """验签并解出 payload；过期、篡改、类型不对都会抛 InvalidTokenError。"""
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )

    if payload.get("type") != "access":
        raise InvalidTokenError("token 类型不正确")

    return payload
