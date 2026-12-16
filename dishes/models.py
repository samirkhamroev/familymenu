"""Модель семейного блюда (каталог блюд)."""

from django.db import models
from django.db.models import Q
from django.urls import reverse
from django.utils.text import slugify
from unidecode import unidecode


class Dish(models.Model):
    """Блюдо из семейного каталога (аналог каталожной сущности Room в методичке)."""

    class Category(models.TextChoices):
        BREAKFAST = "breakfast", "Завтрак"
        SOUP = "soup", "Суп"
        MAIN = "main", "Горячее блюдо"
        SALAD = "salad", "Салат и закуска"
        BAKERY = "bakery", "Выпечка"
        DESSERT = "dessert", "Десерт"
        DRINK = "drink", "Напиток"

    name = models.CharField(
        max_length=150,
        verbose_name="Название блюда",
    )
    slug = models.SlugField(
        max_length=170,
        unique=True,
        blank=True,
        verbose_name="URL-идентификатор (slug)",
    )
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.MAIN,
        verbose_name="Категория",
    )
    cooking_time = models.PositiveIntegerField(
        default=30,
        verbose_name="Время приготовления (мин)",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Описание блюда",
    )
    image = models.ImageField(
        upload_to="dishes/",
        blank=True,
        null=True,
        verbose_name="Фотография блюда",
    )
    family = models.ForeignKey(
        "users.Family",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dishes",
        verbose_name="Семья",
    )
    is_quick = models.GeneratedField(
        expression=Q(cooking_time__lte=30),
        output_field=models.BooleanField(),
        db_persist=True,
        verbose_name="Быстрое блюдо (до 30 мин)",
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"

    def __str__(self):
        return self.name

    def is_fast_enough(self, max_minutes: int) -> bool:
        """Проверяет, укладывается ли блюдо в заданное время приготовления."""
        return self.cooking_time <= max_minutes

    def _build_unique_slug(self) -> str:
        base_slug = slugify(unidecode(self.name)) or "dish"
        candidate = base_slug
        counter = 2
        qs = Dish.objects.all()
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        while qs.filter(slug=candidate).exists():
            candidate = f"{base_slug}-{counter}"
            counter += 1
        return candidate

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._build_unique_slug()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("dishes:detail", kwargs={"slug": self.slug})
