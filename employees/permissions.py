from typing import Any, Protocol

from django.db.models import QuerySet
from django.views import View
from rest_framework import permissions
from rest_framework.request import Request

from .models import Employee


# class HasOwner(Protocol):
#     employee: Employee
#
#
# class IsSelfOnly(permissions.BasePermission):
#     """Разрешение только для владельца объекта"""
#
#     def has_object_permission(self, request: Request, view: Any, obj: HasOwner) -> bool:
#         """Сотрудник может читать/редактировать только свой профиль"""
#         return obj == request.employee


class IsActiveEmployee(permissions.BasePermission):
    """Только активные сотрудники имеют доступ к API"""

    def has_permission(self, request: Request, view: View) -> bool:
        """Дает права только активным сотрудникам"""
        return request.employee and request.employee.is_active

