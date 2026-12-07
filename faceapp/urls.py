from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    # 登录
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # 页面
    path("", views.pages.index, name="index"),
    path("recognize/", views.pages.recognize_page, name="recognize_page"),
    path("persons/", views.pages.person_page, name="person_page"),
    path("records/", views.pages.record_page, name="record_page"),
    path("dashboard/", views.pages.dashboard_page, name="dashboard_page"),

    # 人员接口
    path("api/person/list/", views.person.person_list, name="person_list"),
    path("api/person/<int:pk>/", views.person.person_detail, name="person_detail"),
    path("api/person/create/", views.person.person_create, name="person_create"),
    path("api/person/<int:pk>/update/", views.person.person_update, name="person_update"),
    path("api/person/<int:pk>/delete/", views.person.person_delete, name="person_delete"),

    # 人脸接口
    path("api/face/<int:person_id>/register/", views.face.face_register, name="face_register"),
    path("api/face/recognize/", views.face.face_recognize, name="face_recognize"),
    path("api/face/<int:person_id>/list/", views.face.face_list, name="face_list"),
    path("api/face/<int:face_id>/delete/", views.face.face_delete, name="face_delete"),

    # 记录接口
    path("api/record/list/", views.record.record_list, name="record_list"),

    # 统计接口
    path("api/stats/summary/", views.stats.stats_summary, name="stats_summary"),
]
