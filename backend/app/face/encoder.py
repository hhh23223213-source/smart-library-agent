import numpy as np
import face_recognition
from pathlib import Path
from app.face.paths import FACE_ENCODING_DIR

def extract_encoding(rgb_image):
    """提取人脸特征编码"""
    locations=face_recognition.face_locations(rgb_image,model="hog")

    if len(locations)!=1:
        raise ValueError("图片必须恰好包含一张人脸")

    encodings=face_recognition.face_encodings(rgb_image,locations)

    if not encodings:
        raise ValueError("人脸特征提取失败")

    encoding=encodings[0]

    if encoding.shape!=(128,):
        raise ValueError("人脸特征维度异常")

    return encoding



def save_encoding(
    user_id:int,
    sample_id:int,
    encoding
):
    FACE_ENCODING_DIR.mkdir(parents=True,exist_ok=True)
    user_dir=FACE_ENCODING_DIR/str(user_id)
    user_dir.mkdir(parents=True,exist_ok=True)

    file_path=user_dir/f"{sample_id}.npy"
    np.save(file_path,encoding)

    return str(file_path)
