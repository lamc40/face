from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse

from ..models import RecognizeLog
from ..utils.response import ok


@login_required
def record_list(request):
    """识别记录列表"""
    page = int(request.GET.get("page", 1))
    page_size = int(request.GET.get("size", 15))
    keyword = request.GET.get("q", "").strip()
    result_filter = request.GET.get("result", "").strip()

    qs = RecognizeLog.objects.select_related("person").all()
    if keyword:
        qs = qs.filter(person__code__icontains=keyword) | qs.filter(person__name__icontains=keyword)
    if result_filter:
        qs = qs.filter(result=result_filter)

    total = qs.count()
    start = (page - 1) * page_size
    rows = []
    for r in qs[start:start + page_size]:
        rows.append({
            "id": r.id,
            "result": r.result,
            "distance": r.distance,
            "image": r.image.url if r.image else "",
            "created_at": r.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "person": {
                "id": r.person.id, "code": r.person.code,
                "name": r.person.name, "department": r.person.department,
            } if r.person else None,
        })
    return ok({"rows": rows, "total": total, "page": page, "page_size": page_size})
