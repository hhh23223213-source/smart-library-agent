
from logging.config import fileConfig

from alembic import context

from app.db.base import Base
from app.db.session import engine
from app.models import User

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 告诉 Alembic 所有模型的元数据
target_metadata = Base.metadata


def run_migrations_offline():
    """
    离线模式：根据数据库 URL 生成迁移 SQL。
    """
    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """
    在线模式：连接数据库执行迁移。
    """
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
