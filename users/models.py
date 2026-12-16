"""Модели пользователей и семей (ПР14)."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class Family(models.Model):
    """Семья, объединяющая пользователей для учёта семейных блюд."""

    name = models.CharField(
        max_length=150,
        verbose_name="Название семьи",
    )
    invite_code = models.CharField(
        max_length=32,
        unique=True,
        verbose_name="Код приглашения",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание традиций",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Семья"
        verbose_name_plural = "Семьи"

    def __str__(self):
        return self.name


class User(AbstractUser):
    """Пользовательская модель на основе AbstractUser с отображаемым именем и семьёй."""

    name = models.CharField(
        max_length=150,
        verbose_name="Имя",
    )
    family = models.ForeignKey(
        Family,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
        verbose_name="Семья",
    )

    REQUIRED_FIELDS = ["email", "name"]

    class Meta:
        ordering = ("name", "username")
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.name or self.username
