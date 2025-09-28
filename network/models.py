from django.db import models


class Contact(models.Model):
    """Модель Контакт"""

    name = models.CharField(
        max_length=100,
        verbose_name="Наименование предприятия",
        help_text="Введите наименование предприятия для быстрого поиска контактов",
    )
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
        help_text="Укажите email",
    )
    country = models.CharField(
        max_length=100,
        verbose_name="Страна",
        help_text="Укажите страну",
    )
    city = models.CharField(max_length=100, verbose_name="Город", help_text="Укажите город")
    street = models.CharField(max_length=100, verbose_name="Улица", help_text="Укажите улицу")
    house_number = models.CharField(max_length=10, verbose_name="Номер дома", help_text="Укажите номер дома")

    def __str__(self) -> str:
        """Строковое отображение контакта"""
        return f"{self.name}: {self.country}, {self.city}, {self.street}, {self.house_number} ({self.email})"

    class Meta:
        verbose_name = "Контакт"
        verbose_name_plural = "Контакты"
        ordering = ["city"]


class Product(models.Model):
    """Модель Продукт"""

    name = models.CharField(
        max_length=100,
        verbose_name="Наименование",
        help_text="Введите наименование товара",
    )
    model = models.TextField(
        max_length=100,
        verbose_name="Модель",
        help_text="Введите модель товара",
    )
    release_date = models.DateField(
        help_text="Дата выхода на рынок",
    )

    def __str__(self) -> str:
        """Строковое отображение продукта"""
        return f"Наименование: {self.name}, модель: {self.model}, дата выхода - {self.release_date}"

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ["name"]

        constraints = [
            models.UniqueConstraint(
                fields=["name", "model"],
                name="unique_product",
                violation_error_message="Продукт с такими наименованием и моделью уже существует!",
            ),
        ]


class NetworkElement(models.Model):
    """Модель Элемент сети (Поставщик)"""

    ELEMENT_TYPES = (
        ("factory", "Завод"),
        ("retail", "Розничная сеть"),
        ("entrepreneur", "Индивидуальный предприниматель"),
    )

    name = models.CharField(
        max_length=100,
        verbose_name="Наименование звена сети",
        help_text="Введите наименование звена сети",
    )
    element_type = models.CharField(
        max_length=20,
        choices=ELEMENT_TYPES,
        verbose_name="Тип элемента",
    )
    contacts = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
    )
    products = models.ManyToManyField(Product)
    supplier = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,  # запрет удаления, если есть зависимые объекты
        null=True,
        blank=True,
        related_name="children",
    )
    debt = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=0,
        verbose_name="Задолженность",
        help_text="Введите задолженность",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Время создания",
    )

    def __str__(self) -> str:
        """Строковое отображение элемента сети"""

        return f"Поставщик: {self.element_type} '{self.name}'"

    class Meta:
        verbose_name = "Элемент сети"
        verbose_name_plural = "Элементы сети"
        ordering = ["name"]

        constraints = [
            models.CheckConstraint(
                check=models.Q(debt__gte=0),
                name="debt_non_negative",
                violation_error_message="Задолженность не может быть отрицательной!",
            ),
            models.CheckConstraint(
                check=models.Q(
                    models.Q(element_type="factory", supplier__isnull=True)
                    | models.Q(element_type__in=["retail", "entrepreneur"]),
                ),
                name="factory_no_supplier",
                violation_error_message="Завод не может иметь поставщика!",
            ),
            models.UniqueConstraint(
                fields=["name"],
                condition=models.Q(supplier__isnull=True),
                name="unique_factory_name",
                violation_error_message="Завод с таким названием уже существует!",
            ),
            models.UniqueConstraint(
                fields=["name", "supplier"],
                condition=models.Q(supplier__isnull=False),
                name="unique_network_element",
                violation_error_message="Элемент с такими названием и поставщиком уже существует!",
            ),
            models.CheckConstraint(
                check=models.Q(
                    models.Q(element_type="factory", debt__isnull=True)
                    | models.Q(element_type="factory", debt=0)
                    | models.Q(element_type__in=["retail", "entrepreneur"], debt__isnull=False, debt__gte=0),
                ),
                name="check_debt_validation",
                violation_error_message="Для завода задолженность не заполняется (всегда равна 0.00), для остальных обязательна (может быть равна 0.00)!",
            ),
        ]

    @property
    def level(self):
        """Вычисляет уровень иерархии динамически"""

        if self.supplier is None:
            return 0

        level = 0
        current = self
        while current.supplier:
            level += 1
            current = current.supplier
            if level > 2:
                break
        return level
