from sqlalchemy.orm import Session

from app.models import ActivityLog


def log_activity(db: Session, user_id: int | None, action: str, detail: str | None = None) -> None:
    """写一条行为日志，独立提交（日志失败不影响主业务）。"""
    db.add(ActivityLog(user_id=user_id, action=action, detail=detail))
    db.commit()
