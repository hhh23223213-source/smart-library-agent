"""从 ORL 数据集批量提取人脸编码，建立 subject_id -> 编码 的映射（离线，不写 DB）。
用法：python scripts/enroll_dataset.py ../data/face/orl
"""
import sys
from pathlib import Path
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # 把 backend 加入 sys.path

from app.face.encoder import extract_encoding, save_encoding


def enroll_subject(subject_dir: Path, subject_id: int) -> int:
    count = 0
    for img_path in sorted(subject_dir.glob("*.pgm")):
        gray = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
        if gray is None:
            print(f"  [跳过] 读取失败 {img_path.name}")
            continue
        # 灰度 -> 3 通道 RGB（face_recognition 的 128 维编码要求 RGB）
        rgb = cv2.cvtColor(gray, cv2.COLOR_GRAY2RGB)
        try:
            encoding = extract_encoding(rgb)   # 内部已校验"恰好一张脸"
        except ValueError as e:
            print(f"  [跳过] {img_path.name}: {e}")
            continue
        sample_id = int(img_path.stem)          # 1.pgm -> 样本号 1
        save_encoding(subject_id, sample_id, encoding)
        count += 1
    return count


def main(orl_dir: str) -> None:
    root = Path(orl_dir)
    subjects = sorted(d for d in root.iterdir() if d.is_dir() and d.name.startswith("s"))
    total = 0
    for d in subjects:
        n = enroll_subject(d, int(d.name[1:]))  # s1 -> 1
        total += n
        print(f"subject {d.name}: 登记 {n} 个样本")
    print(f"\n完成：共 {total} 个编码 -> data/face/encodings/")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法：python scripts/enroll_dataset.py <orl目录>")
        sys.exit(1)
    main(sys.argv[1])
