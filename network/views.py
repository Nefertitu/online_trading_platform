from typing import Any, Union, Optional, Sequence

from django.shortcuts import render
from django.db.models import QuerySet
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import permissions, serializers, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.request import Request
from rest_framework.response import Response

from .models import NetworkElement
from .serializers import NetworkElementSerializer
from .permissions import CantUpdateDebt
from employees.permissions import IsActiveEmployee


class NetworkElementViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с поставщиками"""

    queryset = NetworkElement.objects.all()
    serializer_class = NetworkElementSerializer
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = [
        "country",
    ]  # Пример запроса: /api/network/?search=Белоруссия
    ordering_fields = [
        "country",
        "city",
        "name",
        "created_at",
    ]  # Пример запроса: /api/network/?ordering=-country,city,name
    ordering = ["-country"]
    filterset_fields = ["country",]  # Пример запроса: /api/network/?country=pending&owner=1

    def get_queryset(self) -> QuerySet[NetworkElement] | None:
        """Фильтрация данных по правам пользователя"""

        employee = self.request.employee

        if employee.is_active:
            return NetworkElement.objects.all()
        else:
            return NetworkElement.objects.none()

    def get_permissions(self) -> Sequence[Any]:
        """
        Управление разрешениями - только активные сотрудники
        могут работать с данными поставщиков в API
        """
        if self.action in ["create", "list", "retrieve", "destroy"]:
            return [permissions.IsActiveEmployee()]
        elif self.action in ["partial_update", "update"]:
            return [permissions.IsActiveEmployee(), CantUpdateDebt()]

    def update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """При полном обновлении данных поставщика запрещено изменение поля 'debt'"""

        if "debt" in request.data:
            raise ValidationError({"debt": "Обновление задолженности запрещено через API"})
        return super().update(request, *args, **kwargs)

    def partial_update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """При частичном обновлении данных поставщика запрещено изменение поля 'debt'"""

        if "debt" in request.data:
            raise ValidationError({"debt": "Обновление задолженности запрещено через API"})
        return super().partial_update(request, *args, **kwargs)

