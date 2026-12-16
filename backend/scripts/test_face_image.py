from app.face.detector import (read_image,convert_to_rgb,detect_faces)
from pathlib import Path

def main():
    BASE_DIR = Path(__file__).resolve().parents[2]   #项目根smart-library-agent
    img_path = BASE_DIR/"data"/"face"/"image"/"1.jpg"

    if not img_path.exists():
        raise FileNotFoundError(f"图片不存在: {img_path}")
    
    image = read_image(str(img_path))
    rgb_image=convert_to_rgb(image)
    locations=detect_faces(rgb_image)
    print("检测到人脸数量：",len(locations))

    for index,location in enumerate(locations):
        print(f"第{index+1}张人脸",location)

if __name__=="__main__":
    main()