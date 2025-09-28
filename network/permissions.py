# from django.views import View
# from rest_framework import permissions
# from rest_framework.request import Request
#
#
# class CantUpdateDebt(permissions.BasePermission):
#     """Запрещает обновление поля 'debt' через API"""
#
#     def has_permission(self, request: Request, view: View) -> bool:
#         """Запрет обновления задолженности"""
#
#         if request.method in ["PUT", "PATCH"]:
#             if "debt" in request.data:
#                 return False
#         return True
