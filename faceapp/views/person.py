from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from ..models import Person
from ..utils.response import fail, ok


@login_required
def person_list(request):
    """人员列表（分页）"""
    keyword = request.GET.get("q", "").strip()
    page = int(request.GET.get("page", 1))
    page_size = int(request.GET.get("size", 10))
    qs = Person.objects.all().order_by("code")
    if keyword:
        qs = qs.filter(code__icontains=keyword) | qs.filter(name__icontains=keyword)
    total = qs.count()
    start = (page - 1) * page_size
    rows = list(qs[start:start + page_size].values(
        "id", "code", "name", "department", "status", "remark", "created_at"
    ))
    for r in rows:
        r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M:%S")
    return ok({"rows": rows, "total": total, "page": page, "page_size": page_size})


@login_required
def person_detail(request, pk):
    p = get_object_or_404(Person, pk=pk)
    data = {
        "id": p.id, "code": p.code, "name": p.name,
        "department": p.department, "status": p.status,
        "remark": p.remark,
        "face_count": p.faces.count(),
    }
    return ok(data)


@csrf_exempt
@login_required
def person_create(request):
    code = request.POST.get("code", "").strip()
    name = request.POST.get("name", "").strip()
    department = request.POST.get("department", "").strip()
    status = request.POST.get("status", Person.STATUS_ACTIVE)
    remark = request.POST.get("remark", "").strip()
    if not code or not name:
        return fail("编号和姓名不能为空")
    if Person.objects.filter(code=code).exists():
        return fail(f"编号 {code} 已存在")
    p = Person.objects.create(
        code=code, name=name, department=department, status=status, remark=remark
    )
    return ok({"id": p.id})


@csrf_exempt
@login_required
def person_update(request, pk):
    p = get_object_or_404(Person, pk=pk)
    p.name = request.POST.get("name", p.name).strip()
    p.department = request.POST.get("department", p.department).strip()
    p.status = request.POST.get("status", p.status)
    p.remark = request.POST.get("remark", p.remark).strip()
    p.save()
    return ok()


@csrf_exempt
@login_required
def person_delete(request, pk):
    p = get_object_or_404(Person, pk=pk)
    p.delete()
    return ok()
