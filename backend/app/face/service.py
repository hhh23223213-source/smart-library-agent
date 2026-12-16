"""人脸业务逻辑：注册与 1:N 识别。路由只做参数解析与响应。"""
import numpy as np
from sqlalchemy.orm import Session

from app.core.config import settings
from app.crud import face as face_crud
from app.face.detector import read_image_from_bytes, convert_to_rgb
from app.face.encoder import extract_encoding, save_encoding
from app.face.matcher import match_face


def load_all_encodings(db: Session) -> list[dict]:
    """加载库中全部已登记编码 -> [{"user_id": int, "encoding": np.ndarray}]"""
    items = []
    for s in face_crud.list_all(db):
        try:
            items.append({"user_id": s.user_id, "encoding": np.load(s.encoding_path)})
        except (OSError, ValueError):
            continue   # 编码文件损坏则跳过，不影响其他人登录
    return items


def enroll(db: Session, user_id: int, image_bytes: bytes) -> int:
    """登记一张样本，返回新样本 id。"""
    image_bgr = read_image_from_bytes(image_bytes)
    encoding = extract_encoding(convert_to_rgb(image_bgr))  # 恰好一张脸，否则抛 ValueError

    sample = face_crud.create_face_sample(db, user_id=user_id)
    path = save_encoding(user_id, sample.id, encoding)
    sample.encoding_path = path
    db.commit()          # 编码落盘 + 记录，一次提交
    db.refresh(sample)
    return sample.id


def identify(db: Session, image_bytes: bytes) -> int | None:
    """1:N 识别：返回匹配到的 user_id；识别失败返回 None。"""
    image_bgr = read_image_from_bytes(image_bytes)
    query_encoding = extract_encoding(convert_to_rgb(image_bgr))

    result = match_face(load_all_encodings(db), query_encoding, settings.FACE_MATCH_THRESHOLD)
    return result["user_id"] if result["matched"] else None
