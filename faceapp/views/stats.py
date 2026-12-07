from datetime import date, timedelta

from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import JsonResponse

from ..models import RecognizeLog
from ..utils.response import ok


@login_required
def stats_summary(request):
    """今日 + 7 天统计"""
    today = date.today()
    today_qs = RecognizeLog.objects.filter(created_at__date=today)
    today_total = today_qs.count()
    today_success = today_qs.filter(result=RecognizeLog.RESULT_SUCCESS).count()
    today_fail = today_total - today_success
    today_rate = round(today_success / today_total * 100, 1) if today_total else 0

    # 近 7 天每天总量和成功数
    days_labels = []
    days_total = []
    days_success = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        days_labels.append(d.strftime("%m-%d"))
        day_qs = RecognizeLog.objects.filter(created_at__date=d)
        days_total.append(day_qs.count())
        days_success.append(day_qs.filter(result=RecognizeLog.RESULT_SUCCESS).count())

    # 结果分布（最近 100 条）
    recent_ids = list(
        RecognizeLog.objects.order_by("-id").values_list("id", flat=True)[:100]
    )
    dist = list(
        RecognizeLog.objects.filter(id__in=recent_ids)
        .values("result")
        .annotate(cnt=Count("id"))
    )
    dist_map = {d["result"]: d["cnt"] for d in dist}
    result_map = {
        "success": "识别成功", "low": "相似度偏低", "unmatched": "未查询到",
        "no_face": "未检测到人脸", "multi_face": "多张人脸", "too_small": "人脸过小",
    }
    pie_data = [{"name": result_map.get(k, k), "value": v} for k, v in dist_map.items()]

    return ok({
        "today": {
            "total": today_total, "success": today_success,
            "fail": today_fail, "rate": today_rate,
        },
        "trend": {
            "labels": days_labels, "total": days_total, "success": days_success,
        },
        "pie": pie_data,
    })
