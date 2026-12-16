import numpy as np
import face_recognition


def match_face(known_items, query_encoding, threshold):
    """1:N 识别：在已登记样本里找最像 query 的一个。
    known_items: list[dict]，每个元素 {"user_id": int, "encoding": np.ndarray}
    返回 {"matched": bool, "user_id": int|None, "distance": float|None}
    """
    if not known_items:
        return {"matched": False, "user_id": None, "distance": None}

    encodings = [item["encoding"] for item in known_items]
    distances = face_recognition.face_distance(encodings, query_encoding)

    best_idx = int(np.argmin(distances))
    min_distance = float(distances[best_idx])

    if min_distance < threshold:
        return {"matched": True, "user_id": known_items[best_idx]["user_id"], "distance": min_distance}
    return {"matched": False, "user_id": None, "distance": min_distance}
