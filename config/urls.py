from django.contrib import admin
from django.urls import include, path
from rest_framework import permissions

urlpatterns = [
    path("admin/", admin.site.urls),
    path("employees/", include("employees.urls", namespace="employees")),
    # path("habits/", include("habits.urls", namespace="habits")),
]

