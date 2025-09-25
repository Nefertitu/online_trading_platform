from typing import Any, Protocol

from django.db.models import QuerySet
from django.views import View
from rest_framework import permissions
from rest_framework.request import Request

from .models import Employee


class HasOwner(Protocol):
    employee: Employee


class IsSelfOnly(permissions.BasePermission):
    """Разрешение только для владельца объекта"""

    def has_object_permission(self, request: Request, view: Any, obj: HasOwner) -> bool:
        """ "Сотрудник может читать/редактировать только свой профиль"""
        return obj == request.employee
