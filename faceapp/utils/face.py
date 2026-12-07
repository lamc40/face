"""人脸检测、特征提取与 1:N 比对。"""

import numpy as np
from PIL import Image, ImageOps
from django.conf import settings

from ..models import FaceFeature, Person

RESULT_MESSAGES = {
    "success": "识别成功",
    "low": "相似度偏低，请调整姿态后重试",
    "unmatched": "数据库中未查询到该人员",
    "no_face": "未检测到人脸，请正对摄像头",
    "multi_face": "检测到多张人脸，请保证画面中只有一人",
    "too_small": "人脸过小，请靠近摄像头",
}


def validate_upload(uploaded):
    if uploaded is None:
        return "未接收到图片"
    if uploaded.size > settings.FACE_MAX_UPLOAD_MB * 1024 * 1024:
        return f"图片不能超过 {settings.FACE_MAX_UPLOAD_MB}MB"
    name = (uploaded.name or "").lower()
    if not name.endswith((".jpg", ".jpeg", ".png")):
        return "仅支持 JPG / PNG 格式图片"
    return None


def _import_fr():
    """懒加载 face_recognition（导入慢，避免每次启动都加载）。"""
    import face_recognition
    return face_recognition


def analyze(file_obj):
    """检测 + 质量校验 + 特征提取。"""
    fr = _import_fr()
    image = ImageOps.exif_transpose(Image.open(file_obj)).convert("RGB")
    image.thumbnail((800, 800))
    rgb = np.array(image)

    locations = fr.face_locations(rgb, model="hog")
    if not locations:
        return {"result": "no_face", "message": RESULT_MESSAGES["no_face"]}
    if len(locations) > 1:
        return {"result": "multi_face", "message": RESULT_MESSAGES["multi_face"]}

    top, right, bottom, left = locations[0]
    size = min(right - left, bottom - top)
    if size < settings.FACE_MIN_SIZE:
        return {"result": "too_small", "message": RESULT_MESSAGES["too_small"], "size": size}

    encodings = fr.face_encodings(rgb, known_face_locations=[locations[0]], num_jitters=1)
    if not encodings:
        return {"result": "no_face", "message": RESULT_MESSAGES["no_face"]}

    return {
        "result": "ok",
        "message": "人脸特征提取成功",
        "embedding": encodings[0].tolist(),
        "box": [left, top, right, bottom],
        "size": size,
    }


def match(embedding):
    """与在册人员做 1:N 比对。"""
    fr = _import_fr()
    features = list(
        FaceFeature.objects.filter(person__status=Person.STATUS_ACTIVE)
        .select_related("person")
    )
    if not features:
        return {"result": "unmatched", "person": None, "distance": None}

    matrix = np.array([item.embedding for item in features], dtype=np.float64)
    distances = fr.face_distance(matrix, np.array(embedding, dtype=np.float64))
    best_index = int(np.argmin(distances))
    distance = float(distances[best_index])
    person = features[best_index].person

    if distance <= settings.FACE_MATCH_THRESHOLD:
        result = "success"
    elif distance <= settings.FACE_LOW_THRESHOLD:
        result = "low"
    else:
        result = "unmatched"
        person = None

    return {"result": result, "person": person, "distance": distance}
