import cv2
import face_recognition
import numpy as np


def read_image_from_bytes(data: bytes):
    """从上传字节流解码成 BGR 图（比 cv2.imread 更稳）。"""
    image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("图片解码失败")
    return image


# def read_image(image_path:str):
#     """OpenCV读取图片"""
#     image=cv2.imread(image_path)

#     if image is None:
#         raise ValueError("图片读取失败")
#     return image

def convert_to_rgb(image):
    """BGR > RGB"""
    rgb_image=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
    return rgb_image

def detect_faces(rgb_image):
    """检测图片中的人脸,hot人脸检测模型"""
    locations=face_recognition.face_locations(rgb_image,model="hog")
    return locations