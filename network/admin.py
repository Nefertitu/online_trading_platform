from django.contrib import admin
from django.http import HttpRequest
from django.db.models import Q, QuerySet
from django.utils.html import format_html

from network.models import Contact, Product, NetworkElement


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Администрирование продуктов. Включает отображение основных
    характеристик продуктов, фильтрацию по имени,
    а также поиск по наименованию и модели"""

    list_display = (
        "id",
        "name",
        "model",
        "release_date",
    )
    list_filter = ("name",)
    search_fields = (
        "name",
        "model",
    )


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "country", "city")
    list_filter = ("country", "city")
    search_fields = ("name", "email", "country", "city")


@admin.register(NetworkElement)
class NetworkElementAdmin(admin.ModelAdmin):
    """Администрирование элементов сети"""

    actions = ["clear_debt"]

    list_display = (
        "id",
        "name",
        "supplier_link",
        "get_contact_city",
        "element_type",
        "debt",
        "created_at"
    )

    list_filter = ("contacts__city",)

    def get_contact_city(self, obj: NetworkElement) -> str:
        """Возвращает название города из контактных данных"""
        return obj.contacts.city

    get_contact_city.short_description = "Город"

    def supplier_link(self, obj: NetworkElement) -> str:
        """Ссылка на поставщика в списке объектов"""

        if obj.supplier:
            # Создаем кликабельную ссылку на страницу поставщика
            url = f"../networkelement/{obj.supplier.id}/change/"
            return format_html('<a href="{}">{}</a>', url, obj.supplier.name)
        return "—"

    supplier_link.short_description = "Поставщик"

    @admin.action(description="Очистить задолженность выбранных объектов")
    def clear_debt(self, request: HttpRequest, queryset: QuerySet[NetworkElement]) -> None:
        """Admin action для очистки задолженности"""

        updated = queryset.update(debt=0)
        self.message_user(request, f"Задолженность очищена для {updated} объектов")