from django.contrib.auth.models import AbstractUser
from django.db import models


class Employee(AbstractUser):
    """Модель пользователя с кастомными полями.
    Заменяет стандартный `username` на `email`
    в качестве основного идентификатора."""

    username = None  # type: ignore[assignment]
    email = models.EmailField(
        unique=True,
        verbose_name="Email",
        help_text="Укажите email",
    )
    first_name = models.CharField(
        max_length=50,
        verbose_name="Имя пользователя",
        help_text="Укажите Ваше имя",
    )
    last_name = models.CharField(
        max_length=50,
        verbose_name="Фамилия пользователя",
        help_text="Укажите Вашу фамилию",
        blank=True,
    )
    avatar = models.ImageField(
        upload_to="users/avatars/",
        blank=True,
        null=True,
        verbose_name="Аватар",
        help_text="Загрузите свой аватар",
    )
    is_active = models.BooleanField(
        default=False,
        verbose_name="Активный сотрудник",
        help_text="Назначение ответственного сотрудника"
    )
    position = models.CharField(
        max_length=150,
        verbose_name="Должность сотрудника",
        help_text="Укажите должность сотрудника",
        blank=True,
    )


    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name"]

    class Meta:
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"
        ordering = ["last_name", "first_name"]

        permissions = [
            ("can_clear_debt", "Может очищать задолженность"),
        ]

    @property
    def full_name(self):
        """Возвращает полное имя сотрудника"""

        if self.last_name:
            return f"{self.first_name} {self.last_name}"
        return f"{self.first_name}"

    def __str__(self) -> str:
        """Строковое представление объекта пользователя"""
        return f"{self.full_name} ({self.email}), должность: {self.position}"

