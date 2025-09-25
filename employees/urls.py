from django.contrib.auth.views import LogoutView
from django.urls import include, path
from rest_framework.permissions import AllowAny
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from employees.apps import EmployeesConfig
from employees.views import (
    EmployeeCreateApiView,
    EmployeeProfileViewSet,
)

app_name = EmployeesConfig.name


router = DefaultRouter()
router.register(r"", EmployeeProfileViewSet, basename="employee")

urlpatterns = [
    path("register/", EmployeeCreateApiView.as_view(), name="register"),
    path("login/", TokenObtainPairView.as_view(permission_classes=(AllowAny,)), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("logout/", LogoutView.as_view(next_page="employees:login"), name="logout"),
] + router.urls
