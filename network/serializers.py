from typing import Optional

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import NetworkElement


class NetworkElementSerializer(serializers.ModelSerializer):
    """"""

    country = serializers.SerializerMethodField()
    contacts_info = serializers.SerializerMethodField()
    created_at = serializers.SerializerMethodField()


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
        read_only_fields = ["debt"]  # запрет обновления через API

    def validate(self, data: dict) -> dict | str:
        """Дополнительная валидация для поля 'debt'"""

        self.partial_update = getattr(self, "partial", True)

        if "debt" in self.partial_update:
            raise serializers.ValidationError("Нельзя обновлять задолженность через API!")
        return data

    def get_country(self, obj: NetworkElement) -> dict:
        """Возвращает страну элемента сети (поставщика)"""

        if obj.contacts.country:
            return obj.contacts.country
        return "Страна поставщика не указана!"

    def get_contacts_info(self, obj: NetworkElement) -> dict:
        """Возвращает словарь с контактными данными"""

        if obj.contacts:
            return {
                "email": obj.contacts.email,
                "address": f"{obj.contacts.country}, {obj.contacts.city}, {obj.contacts.street}, {obj.contacts.house_number}",
            }
        return "Контакты не указаны"

    def get_created_at(self, obj: NetworkElement) -> Optional[str]:
        """Форматирует дату создания поставщика в строку"""
        return obj.created_at.strftime("%d.%m.%Y %H:%M") if obj.created_at else None
