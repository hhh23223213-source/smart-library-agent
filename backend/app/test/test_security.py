from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

password = "123456"
hashed = hash_password(password)

print("哈希串:", hashed)
print("密码正确:", verify_password(password, hashed))
print("密码错误:", verify_password("654321", hashed))

token = create_access_token(1)
print("令牌:", token)
print("解出的 payload:", decode_access_token(token))
