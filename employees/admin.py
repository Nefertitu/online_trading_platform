from django.contrib import admin

from .models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    """Администрирование сотрудников. Позволяет управлять
    сотрудниками, с возможностью фильтрации и поиска."""

    list_display = (
        "id",
        "email",
        "first_name",
        "last_name",
        "position",
    )
    list_filter = ("email",)
    search_fields = (
        "email",
        "first_name",
        "last_name",
    )
