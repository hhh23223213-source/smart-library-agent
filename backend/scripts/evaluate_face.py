"""阈值评估：计算 1:N 识别在不同阈值下的正确率，辅助选阈值。
用法：python scripts/evaluate_face.py
"""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.face.matcher import match_face
from app.face.paths import FACE_ENCODING_DIR


def load_all():
    data = {}
    for user_dir in FACE_ENCODING_DIR.iterdir():
        if not user_dir.is_dir():
            continue
        subject_id = int(user_dir.name)
        encs = [np.load(p) for p in sorted(user_dir.glob("*.npy"))]
        if encs:
            data[subject_id] = encs
    return data


def main():
    data = load_all()
    if not data:
        print("未找到编码，请先运行 enroll_dataset.py")
        return

    # 每人前 5 张做「注册库」，后 5 张做「查询」模拟登录
    registered = []
    queries = []
    for subject_id, encs in data.items():
        for enc in encs[:5]:
            registered.append({"user_id": subject_id, "encoding": enc})
        for enc in encs[5:]:
            queries.append((subject_id, enc))

    print(f"注册编码 {len(registered)} 个，查询 {len(queries)} 个\n")
    print("阈值\t正确率")

    for threshold in [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60]:
        correct = 0
        for true_id, q in queries:
            r = match_face(registered, q, threshold)
            if r["matched"] and r["user_id"] == true_id:
                correct += 1
        print(f"{threshold:.2f}\t{correct / len(queries) * 100:.1f}%")


if __name__ == "__main__":
    main()
