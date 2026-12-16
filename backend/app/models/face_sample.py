from datetime import datetime
from sqlalchemy import (Integer,String,DateTime,ForeignKey)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class FaceSample(Base):

    __tablename__ = "face_samples"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    encoding_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    sample_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    model_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="face_recognition_v1"
    )

    consent_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="2026-12-v1"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False
    )