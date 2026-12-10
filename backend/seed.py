"""
测试数据种子脚本：先清空 users 表，再重建一批测试用户。

用途：
    开发 / 测试阶段随时重置测试数据，删错了也不心疼。

用法（在 backend 目录下执行）：
    .\\.venv\\Scripts\\python.exe seed.py

说明：
    - 这里用 TRUNCATE 而不是 DELETE，是因为「重置测试数据」这个场景里，
      我们希望自增 ID 也一起归零（每次重建都从 id=1 开始）。这是受控场景，
      和「日常手滑删一条数据要用 DELETE 以便回滚」是两回事。
    - 密码走 create_user 内部的 hash_password 自动哈希，绝不存明文。
"""

from sqlalchemy import text

from app.crud.user import create_user
from app.db.session import SessionLocal, engine
from app.schemas.user import UserCreate
from app.models import Category


# ---------------------------------------------------------------------------
# 要重建的测试用户：用户名、真实姓名、角色
# 真实姓名是我猜的占位，改成你自己的即可。
# ---------------------------------------------------------------------------
TEST_USERS = [
    ("miejianguo", "灭建国", "admin"),
    ("miech", "灭翠花", "reader"),
    ("lisi", "李四", "reader"),
    ("zhangsan", "张三", "reader"),
    ("wangwu", "王五", "reader"),
    ("mieba", "灭霸", "reader"),
    ("miemie", "灭灭", "reader"),
]


# 要重建的图书分类：分类名、描述
CATEGORIES = [
    ("文学", "中外文学、小说、诗歌、散文等"),
    ("历史", "中国史、世界史、人物传记等"),
    ("哲学", "哲学、宗教、心理学等"),
    ("经济管理", "经济学、金融、企业管理等"),
    ("计算机", "编程、人工智能、数据库等"),
    ("自然科学", "数学、物理、化学、生物等"),
    ("艺术", "美术、音乐、设计等"),
    ("教育", "教育理论、学习方法等"),
    ("社会科学", "社会学、法学、政治等"),
    ("生活百科", "健康、美食、生活常识等"),
]



# 统一密码。注意：UserCreate 里 password 有 min_length=6 的校验，所以这里必须 >= 6 位。
DEFAULT_PASSWORD = "123456"


def clear_users() -> None:
    """清空 users 表（并重置自增 ID）。"""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE users"))
    print("已清空 users 表")


def seed_users() -> None:
    """重建测试用户。"""
    db = SessionLocal()
    try:
        for username, real_name, role in TEST_USERS:
            create_user(
                db,
                UserCreate(
                    username=username,
                    password=DEFAULT_PASSWORD,
                    real_name=real_name,
                    role=role,
                ),
            )
        print(f"已重建 {len(TEST_USERS)} 个测试用户，密码统一为 {DEFAULT_PASSWORD}")
    finally:
        db.close()


def clear_categories() -> None:
    """清空 categories 表（并重置自增 ID）。"""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE categories"))
    print("已清空 categories 表")


def seed_categories() -> None:
    """重建图书分类。"""
    db = SessionLocal()
    try:
        for name, description in CATEGORIES:
            db.add(Category(name=name, description=description))
        db.commit()
        print(f"已重建 {len(CATEGORIES)} 个图书分类")
    finally:
        db.close()


def main() -> None:
    # clear_users()
    # seed_users()
    # clear_categories()
    seed_categories()


if __name__ == "__main__":
    main()
