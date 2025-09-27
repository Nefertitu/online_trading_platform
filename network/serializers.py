from typing import Optional

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import NetworkElement, Product, Contact
from .validators import SupplierValidator


class NetworkElementSerializer(serializers.ModelSerializer):
    """Сериализатор для модели 'NetworkElement'"""

    country = serializers.SerializerMethodField()
    contacts_info = serializers.SerializerMethodField(read_only=True)
    products_info = serializers.SerializerMethodField(read_only=True)
    created_at = serializers.SerializerMethodField()

    name = serializers.CharField(
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "blank": "Поле не может быть пустым!",
            "null": "Поле не может иметь значение null!",
        },
    )

    element_type = serializers.ChoiceField(
        choices=NetworkElement.ELEMENT_TYPES,
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения! Допустимые значения: 'factory', 'retail', 'entrepreneur'.",
            "invalid_choice": "Недопустимый выбор. Допустимые значения: 'factory', 'retail', 'entrepreneur'.",
        },
    )

    contacts = serializers.SlugRelatedField(
        slug_field="name",
        queryset=Contact.objects.all(),
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "does_not_exist": "Несуществующий контакт '{value}' - введите наименование контакта!",
            "incorrect_type": "Неверный тип. Ожидалось значение str, получено значение {data_type}!",
        },
    )

    products = serializers.SlugRelatedField(
        slug_field="model",
        queryset=Product.objects.all(),
        many=True,
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "does_not_exist": "Несуществующая модель '{value}' - введите модель продукта!",
            "incorrect_type": "Неверный тип. Ожидалось значение str, получено значение {data_type}!",
        },
    )

    supplier = serializers.SlugRelatedField(
        slug_field="name",
        queryset=NetworkElement.objects.all(),
        required=False,
        error_messages={
            "does_not_exist": "Несуществующий поставщик '{value}' - введите наименование поставщика!",
            "incorrect_type": "Неверный тип. Ожидалось значение str, получено значение {data_type}!",
            "null": "Данное поле не может иметь значение null!",
        },
    )

    debt = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        # min_value=0.00,
        required=False,
        error_messages={
            "invalid": "Задолженность должна быть числом!",
            # "min_value": "Задолженность не может быть отрицательной!",
            "null": "Данное поле не может иметь значение null!",
        },
    )

    class Meta:
        model = NetworkElement
        fields = (
            "id",
            "name",
            "element_type",
            "contacts",
            "contacts_info",
            "country",
            "products",
            "products_info",
            "supplier",
            "debt",
            "created_at"
        )

        read_only_fields = ["debt", "created_at"]  # запрет обновления через API

        validators = [SupplierValidator()]

    def validate(self, data: dict) -> dict | str:
        """
        Дополнительная валидация для поля 'debt':
        1. Для завода данное поле не заполняется.
        2. Для ИП и розничной сети данное поле обязательно для заполнения
        (задолженность может быть равна 0)
        """

        self.partial_update = getattr(self, "partial", True)

        if self.partial_update and "debt" in data:
            raise serializers.ValidationError(
                {"debt": "Нельзя обновлять задолженность через API!"}
            )

        if data.get("element_type") == "factory" and data.get("debt"):
            raise ValidationError({"debt": "Данное поле для завода не заполняется!"})

        if data.get("element_type") != "factory":
            if not data.get("debt"):
                raise ValidationError({"debt": "Для ИП и розничной сети данное поле обязательно для заполнения!"})
            elif data.get("debt") < 0:
                raise ValidationError({"debt": "Задолженность не может быть отрицательной!"})
        return data

    def get_country(self, obj: NetworkElement) -> dict:
        """Возвращает страну элемента сети (поставщика)"""

        if obj.contacts and obj.contacts.country:
            return obj.contacts.country
        return {"error": "Страна не указана!"}

    def get_contacts_info(self, obj: NetworkElement) -> dict:
        """Возвращает словарь с контактными данными"""

        if obj.contacts:
            return {
                "email": obj.contacts.email,
                "address": f"{obj.contacts.country}, {obj.contacts.city}, {obj.contacts.street}, {obj.contacts.house_number}",
            }
        return {"error": "Контакты не указаны!"}

    def get_products_info(self, obj: NetworkElement) -> dict:
        """Отображение поля продукты"""
        return [{"name": prod.name, "model": prod.model} for prod in obj.products.all()]

    def get_created_at(self, obj: NetworkElement) -> Optional[str]:
        """Форматирует дату создания поставщика в строку"""
        return obj.created_at.strftime("%d.%m.%Y %H:%M") if obj.created_at else None
