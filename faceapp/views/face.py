import os

from django.contrib.auth.decorators import login_required
from django.core.files import File as DjangoFile
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from ..models import FaceFeature, Person, RecognizeLog
from ..utils import face as face_util
from ..utils.response import fail, ok


@csrf_exempt
@login_required
def face_register(request, person_id):
    """给指定人员录入人脸"""
    person = get_object_or_404(Person, pk=person_id)
    err = face_util.validate_upload(request.FILES.get("image"))
    if err:
        return fail(err)
    analysis = face_util.analyze(request.FILES["image"])
    if analysis["result"] != "ok":
        return fail(analysis["message"])

    # 覆盖旧特征
    FaceFeature.objects.filter(person=person).delete()
    feature = FaceFeature(person=person, embedding=analysis["embedding"])
    uploaded = request.FILES["image"]
    feature.image.save(uploaded.name, DjangoFile(uploaded), save=True)
    return ok({"face_id": feature.id, "size": analysis["size"]})


@csrf_exempt
@login_required
def face_recognize(request):
    """上传抓拍图，返回识别结果"""
    err = face_util.validate_upload(request.FILES.get("image"))
    if err:
        return fail(err)

    uploaded = request.FILES["image"]
    analysis = face_util.analyze(uploaded)

    # 先存抓拍图
    log_image_name = f"capture_{request.user.id}_{os.getpid()}_{uploaded.name}"
    log = RecognizeLog(operator=request.user)
    log.image.save(log_image_name, DjangoFile(uploaded), save=False)

    if analysis["result"] != "ok":
        log.result = analysis["result"]
        log.save()
        return ok({
            "result": analysis["result"],
            "message": analysis["message"],
            "log_id": log.id,
        })

    result = face_util.match(analysis["embedding"])
    log.result = result["result"]
    log.distance = result["distance"]
    log.person = result["person"]
    log.save()

    data = {
        "result": result["result"],
        "message": face_util.RESULT_MESSAGES[result["result"]],
        "distance": result["distance"],
        "log_id": log.id,
    }
    if result["person"]:
        data["person"] = {
            "id": result["person"].id,
            "code": result["person"].code,
            "name": result["person"].name,
            "department": result["person"].department,
        }
    return ok(data)


@login_required
def face_list(request, person_id):
    person = get_object_or_404(Person, pk=person_id)
    rows = list(person.faces.values("id", "image", "created_at"))
    for r in rows:
        r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M:%S")
    return ok(rows)


@csrf_exempt
@login_required
def face_delete(request, face_id):
    f = get_object_or_404(FaceFeature, pk=face_id)
    person_id = f.person_id
    f.delete()
    return ok({"person_id": person_id})
