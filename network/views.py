from typing import Any, Optional, Sequence, Union

from django.db.models import QuerySet
from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, serializers, viewsets, status
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.request import Request
from rest_framework.response import Response

from employees.permissions import IsActiveEmployee

from .models import NetworkElement
from .serializers import NetworkElementSerializer


class NetworkElementViewSet(viewsets.ModelViewSet):
    """ViewSet для работы с поставщиками"""

    queryset = NetworkElement.objects.all()
    serializer_class = NetworkElementSerializer
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = [
        "contacts__country",
    ]  # Пример запроса: /api/network/?search=Белоруссия
    ordering_fields = [
        "contacts__country",
        "contacts__city",
        "name",
        "created_at",
    ]  # Пример запроса: /api/network/?ordering=-country,city,name
    ordering = ["-contacts__country"]
    filterset_fields = [
        "contacts__country",
    ]  # Пример запроса: /api/network/?country=pending&owner=1

    def get_queryset(self) -> QuerySet[NetworkElement]:
        """Фильтрация данных по правам пользователя"""

        employee = self.request.user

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
            return [IsActiveEmployee()]
        elif self.action in ["partial_update", "update"]:
            return [IsActiveEmployee()]
        else:
            return [IsActiveEmployee()]

    def update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """При полном обновлении данных поставщика запрещено изменение поля 'debt'"""

        if "debt" in request.data:
            raise ValidationError({"debt": "Обновление задолженности запрещено через API!"})
        return super().update(request, *args, **kwargs)

    def partial_update(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """При частичном обновлении данных поставщика запрещено изменение поля 'debt'"""

        if "debt" in request.data:
            raise ValidationError({"debt": "Обновление задолженности запрещено через API!"})
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """
        Запрещает удаление элементов, являющихся поставщиками для других элементов сети.
        TODO: В будущем можно добавить каскадное удаление через сервисный слой
        """

        instance = self.get_object()

        if instance.children.exists():
            return Response(
                {"error": "Нельзя удалить элемент, который является поставщиком для других элементов"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return super().destroy(request, *args, **kwargs)
