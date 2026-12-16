from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.security import create_access_token
from app.crud import face as face_crud
from app.db.session import get_db
from app.face import service as face_service
from app.models import User
from app.schemas.face import FaceSampleRead
from app.schemas.token import Token

router = APIRouter(prefix="/face", tags=["人脸识别"])


async def _read_image(image: UploadFile) -> bytes:
    data = await image.read()
    if len(data) > settings.FACE_MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="图片过大")
    return data


@router.post("/enroll", response_model=FaceSampleRead, status_code=201)
async def enroll_face(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """当前登录用户登记一张人脸样本（必须登录，只能登记自己的脸）。"""
    data = await _read_image(image)
    if face_crud.count_by_user(db, current_user.id) >= settings.FACE_MAX_SAMPLES:
        raise HTTPException(status_code=409, detail="人脸样本已达上限")
    try:
        sample_id = face_service.enroll(db, current_user.id, data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return face_crud.get(db, sample_id)


@router.post("/verify-login", response_model=Token)
async def verify_face_login(
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """纯人脸登录：不接收用户名，1:N 识别出身份后签发 JWT。"""
    data = await _read_image(image)
    try:
        user_id = face_service.identify(db, data)
    except ValueError:
        raise HTTPException(status_code=401, detail="人脸识别未通过，请正对镜头重试")

    if user_id is None:
        raise HTTPException(status_code=401, detail="人脸识别未通过，请重试或使用账号登录")

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="账号不存在或已禁用")

    return Token(
        access_token=create_access_token(user.id),
        expires_in=settings.JWT_EXPIRE_MINUTES,
    )


@router.get("/samples", response_model=list[FaceSampleRead])
def list_samples(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """当前用户的样本列表。"""
    return face_crud.list_by_user(db, current_user.id)


@router.delete("/samples/{sample_id}", status_code=204)
def delete_sample(
    sample_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除自己的某个人脸样本（撤回授权）。"""
    sample = face_crud.get(db, sample_id)
    if sample is None or sample.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="样本不存在")
    try:
        Path(sample.encoding_path).unlink(missing_ok=True)  # 连落盘文件一起删
    except OSError:
        pass
    face_crud.delete(db, sample)
