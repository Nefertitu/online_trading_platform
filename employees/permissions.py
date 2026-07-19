from django.views import View
from rest_framework import permissions
from rest_framework.request import Request


class IsActiveEmployee(permissions.BasePermission):
    """Только активные сотрудники имеют доступ к API"""

    def has_permission(self, request: Request, view: View) -> bool:
        """Дает права только активным сотрудникам"""
        return request.user and request.user.is_authenticated and request.user.is_active
