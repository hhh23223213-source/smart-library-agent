from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    所有 ORM 模型的基类。
    后续创建的 User、Book 等模型都继承 Base。
    """
    pass
