from django.http import JsonResponse


def ok(data=None):
    return JsonResponse({"status": True, "data": data, "error": None})


def fail(error, data=None):
    return JsonResponse({"status": False, "data": data, "error": error})
