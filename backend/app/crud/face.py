from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FaceSample


def create_face_sample(db: Session, *, user_id: int) -> FaceSample:
    """新增样本并 flush（拿到自增 id，尚未提交），由调用方决定何时 commit。"""
    sample = FaceSample(user_id=user_id, encoding_path="")
    db.add(sample)
    db.flush()
    return sample


def list_by_user(db: Session, user_id: int) -> list[FaceSample]:
    stmt = select(FaceSample).where(FaceSample.user_id == user_id).order_by(FaceSample.id.desc())
    return list(db.scalars(stmt))


def list_all(db: Session) -> list[FaceSample]:
    return list(db.scalars(select(FaceSample)))


def count_by_user(db: Session, user_id: int) -> int:
    stmt = select(FaceSample).where(FaceSample.user_id == user_id)
    return len(list(db.scalars(stmt)))


def get(db: Session, sample_id: int) -> FaceSample | None:
    return db.get(FaceSample, sample_id)


def delete(db: Session, sample: FaceSample) -> None:
    db.delete(sample)
    db.commit()
