from typing import Any, List

from django.db.models import QuerySet
from rest_framework import permissions, serializers, viewsets
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.serializers import BaseSerializer

from .models import Employee
from .permissions import IsSelfOnly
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

    def get_permissions(self) -> List[permissions.BasePermission]:
        """
        Управление разрешениями:
        (GET /users/        # Список (общий только админы, аутентифицированные пользователи свой)
        GET /users/{id}/    # Просмотр (только владелец)
        PUT /users/{id}/    # Полное обновление (только владелец)
        PATCH /users/{id}/  # Частичное обновление (только владелец)
        DELETE /users/{id}/ # Удаление (только админы)
        )
        """

        if self.action == "create":
            return [permissions.AllowAny()]
        elif self.action in ["retrieve", "update", "partial_update"]:
            return [permissions.IsAuthenticated(), IsSelfOnly()]

        elif self.action in ["list","destroy"]:
            return [permissions.IsAuthenticated()]
        else:
            return [permissions.IsAuthenticated()]

    def get_queryset(self) -> QuerySet[Employee]:
        """Фильтрация - пользователь видит только себя, админ всех"""

        if self.request.employee.is_superuser:
            return Employee.objects.all()
        return Employee.objects.filter(pk=self.request.employee.id)
