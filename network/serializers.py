from typing import Optional

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import NetworkElement, Product


class NetworkElementSerializer(serializers.ModelSerializer):
    """Сериализатор для модели 'NetworkElement'"""

    country = serializers.SerializerMethodField()
    contacts_info = serializers.SerializerMethodField()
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
            "required": "Поле обязательно для заполнения!",
            "invalid_choice": "Недопустимый выбор. Допустимые значения: {choices}",
        },
    )

    contacts = serializers.PrimaryKeyRelatedField(
        queryset=Contact.objects.all(),
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "does_not_exist": "Недопустимый pk '{pk_value}' - контакт с таким pk не существует!",
            "incorrect_type": "Неверный тип. Ожидалось значение pk, получено {data_type}!",
        },
    )

    products = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        many=True,
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "does_not_exist": "Недопустимый pk '{pk_value}' - продукт с таким pk не существует!",
            "incorrect_type": "Неверный тип. Ожидалось значение pk, получено {data_type}!",
        },
    )

    supplier = serializers.PrimaryKeyRelatedField(
        queryset=NetworkElement.objects.all(),
        required=True,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "does_not_exist": "Недопустимый pk '{pk_value}' - поставщик с таким pk не существует!",
            "incorrect_type": "Неверный тип. Ожидалось значение pk, получено {data_type}!",
        },
    )

    debt = serializers.DecimalField(
        required=True,
        min_value=0,
        error_messages={
            "required": "Поле обязательно для заполнения!",
            "min_value": "Значение не может быть меньше отрицательным!",
            "blank": "Поле не может быть пустым!",
            "null": "Поле не может иметь значение null!",
        },
    )

    class Meta:
        model = NetworkElement
        fields = (
            "id",
            "name",
            "element_type",
            "contacts_info",
            "products",
            "supplier",
            "debt",
            "created_at"
        )
        read_only_fields = ["debt", "created_at"]  # запрет обновления через API

    def validate(self, data: dict) -> dict | str:
        """Дополнительная валидация для поля 'debt'"""

        self.partial_update = getattr(self, "partial", True)

        if self.partial_update and "debt" in data:
            raise serializers.ValidationError(
                {"debt": "Нельзя обновлять задолженность через API!"}
            )

        if not self.partial_update and "debt" in data:
            raise serializers.ValidationError(
                {"debt": "Нельзя устанавливать задолженность через API!"}
            )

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

    def get_created_at(self, obj: NetworkElement) -> Optional[str]:
        """Форматирует дату создания поставщика в строку"""
        return obj.created_at.strftime("%d.%m.%Y %H:%M") if obj.created_at else None
