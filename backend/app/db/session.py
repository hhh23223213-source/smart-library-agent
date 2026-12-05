from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# 创建数据库连接 URL
DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=settings.MYSQL_USER,
    password=settings.MYSQL_PASSWORD,
    host=settings.MYSQL_HOST,
    port=settings.MYSQL_PORT,
    database=settings.MYSQL_DATABASE,
    query={"charset": "utf8mb4"},
)

# 创建数据库引擎
engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)

# 创建数据库 Session 工厂
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

# 为 FastAPI 提供数据库 Session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
