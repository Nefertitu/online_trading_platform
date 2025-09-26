from django.contrib import admin
from django.urls import include, path
from rest_framework import permissions

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/employees/", include("employees.urls", namespace="employees")),
    path("api/network/", include("network.urls", namespace="network")),
]

