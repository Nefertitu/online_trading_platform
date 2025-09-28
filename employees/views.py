from typing import Any, List

from django.db.models import QuerySet
from rest_framework import permissions, serializers, viewsets
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.serializers import BaseSerializer

from employees.permissions import IsActiveEmployee

from .models import Employee
from .serializers import EmployeeProfileSerializer


class EmployeeCreateApiView(CreateAPIView):
    """Класс для создания профиля пользователя"""

    serializer_class = EmployeeProfileSerializer
    queryset = Employee.objects.all()
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer: BaseSerializer[Any]) -> None:
        """Метод для создания профиля сотрудника (POST /register/)"""

        serializer.save(is_active=True)


class EmployeeProfileViewSet(viewsets.ModelViewSet):
    """Управление пользователями (требуется аутентификация)"""

    serializer_class = EmployeeProfileSerializer
    queryset = Employee.objects.all()
    permissions_classes = [IsActiveEmployee()]

    def get_queryset(self) -> QuerySet[Employee]:
        """Фильтрация - пользователь видит только себя, админ всех"""

        if self.request.user.is_superuser:
            return Employee.objects.all()

        if self.request.user.pk is None:
            return Employee.objects.none()

        return Employee.objects.filter(id=self.request.user.pk)
