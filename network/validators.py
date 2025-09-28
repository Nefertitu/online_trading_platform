from typing import Any

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import NetworkElement


class SupplierValidator:
    """Класс-валидатор для валидации поля 'supplier'"""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Класс-валидатор работает с фиксированными полями"""
        pass

    def __call__(self, data: dict) -> None:
        """
        1. Поле 'supplier' для завода не заполняется.
        2. Поле 'supplier' обязательно для заполнения для ИП и розничной сети.
        """

        element_type = data.get("element_type")
        supplier = data.get("supplier")
        name = data.get("name")

        if element_type == "factory" and supplier:
            raise serializers.ValidationError("'supplier': Данное поле для завода не заполняется!")

        if element_type in ["entrepreneur", "retail"]:
            if not supplier:
                raise serializers.ValidationError(
                    "'supplier': Данное поле обязательно для заполнения для ИП и розничной сети!"
                )
            if NetworkElement.objects.filter(name=name, supplier=supplier).exists():
                raise ValidationError("Элемент с такими названием и поставщиком уже существует!")
            if supplier and name and supplier.name == name:
                raise serializers.ValidationError("Поставщик не должен совпадать с элементом сети!")

        return data
