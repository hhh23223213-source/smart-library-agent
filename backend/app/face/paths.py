"""人脸模块的路径唯一入口：所有落盘/读取都从这里拿目录，禁止各写各的。"""
from pathlib import Path

# backend/app/face/paths.py -> 上溯三级到项目根 smart-library-agent/
PROJECT_ROOT = Path(__file__).resolve().parents[3]

FACE_ENCODING_DIR = PROJECT_ROOT / "data" / "face" / "encodings"   # 128 维编码 .npy
FACE_SAMPLE_DIR = PROJECT_ROOT / "data" / "face" / "samples"       # 原始样本图片

def ensure_dirs() -> None:
    """确保目录存在（幂等，可反复调用）。"""
    FACE_ENCODING_DIR.mkdir(parents=True, exist_ok=True)
    FACE_SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
