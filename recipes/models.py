"""Модели ингредиентов, рецептов и состава рецепта."""

from django.conf import settings
from django.db import models
from django.utils import timezone


class Ingredient(models.Model):
    """Справочник ингредиентов с единицей измерения по умолчанию."""

    class Unit(models.TextChoices):
        GRAM = "g", "г"
        ML = "ml", "мл"
        PCS = "pcs", "шт."
        TBSP = "tbsp", "ст. л."
        TSP = "tsp", "ч. л."
        TASTE = "taste", "по вкусу"

    name = models.CharField(
        max_length=120,
        unique=True,
        verbose_name="Название ингредиента",
    )
    default_unit = models.CharField(
        max_length=16,
        choices=Unit.choices,
        default=Unit.GRAM,
        verbose_name="Единица измерения",
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Ингредиент"
        verbose_name_plural = "Ингредиенты"

    def __str__(self):
        return f"{self.name} ({self.get_default_unit_display()})"


class RecipeQuerySet(models.QuerySet):
    """Пользовательский QuerySet для выборок рецептов по статусу, блюду и дате."""

    def active(self):
        return self.filter(status=Recipe.Status.ACTIVE)

    def archived(self):
        return self.filter(status=Recipe.Status.ARCHIVED)

    def drafts(self):
        return self.filter(status=Recipe.Status.DRAFT)

    def for_date(self, target_date):
        return self.filter(planned_date=target_date)

    def for_dish(self, dish):
        return self.filter(dish=dish)


class RecipeManager(models.Manager):
    """Менеджер рецептов, проксирующий методы RecipeQuerySet."""

    def get_queryset(self):
        return RecipeQuerySet(self.model, using=self._db)

    def active(self):
        return self.get_queryset().active()

    def archived(self):
        return self.get_queryset().archived()

    def drafts(self):
        return self.get_queryset().drafts()

    def for_date(self, target_date):
        return self.get_queryset().for_date(target_date)

    def for_dish(self, dish):
        return self.get_queryset().for_dish(dish)


class Recipe(models.Model):
    """Семейный рецепт приготовления блюда (владельческая сущность со статусом и датой)."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Активный"
        DRAFT = "draft", "Черновик"
        ARCHIVED = "archived", "В архиве"

    title = models.CharField(
        max_length=180,
        verbose_name="Название рецепта",
    )
    dish = models.ForeignKey(
        "dishes.Dish",
        on_delete=models.PROTECT,
        related_name="recipes",
        verbose_name="Блюдо",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="recipes",
        verbose_name="Автор рецепта",
    )
    planned_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Дата приготовления в меню",
    )
    servings = models.PositiveSmallIntegerField(
        default=4,
        verbose_name="Количество порций",
    )
    cooking_time = models.PositiveIntegerField(
        default=30,
        verbose_name="Время приготовления (мин)",
    )
    instructions = models.TextField(
        verbose_name="Пошаговый рецепт",
    )
    ingredients = models.ManyToManyField(
        Ingredient,
        through="RecipeIngredient",
        related_name="recipes",
        blank=True,
        verbose_name="Ингредиенты",
    )
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name="Статус",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Создан",
    )

    objects = RecipeManager()

    class Meta:
        ordering = ("planned_date", "id")
        verbose_name = "Рецепт"
        verbose_name_plural = "Рецепты"
        permissions = [
            ("archive_any_recipe", "Может отправлять в архив любые рецепты"),
        ]

    def __str__(self):
        return f"{self.title} ({self.dish.name})"

    def archive(self):
        """Переводит рецепт в архив без удаления записи из базы данных."""
        self.status = self.Status.ARCHIVED
        self.save(update_fields=["status"])


class RecipeIngredient(models.Model):
    """Промежуточная модель количества ингредиента в конкретном рецепте."""

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="recipe_ingredients",
        verbose_name="Рецепт",
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.PROTECT,
        related_name="recipe_usages",
        verbose_name="Ингредиент",
    )
    amount = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=100,
        verbose_name="Количество",
    )
    note = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Примечание",
    )

    class Meta:
        verbose_name = "Ингредиент рецепта"
        verbose_name_plural = "Ингредиенты рецепта"
        constraints = [
            models.UniqueConstraint(
                fields=["recipe", "ingredient"],
                name="unique_recipe_ingredient",
            )
        ]

    def __str__(self):
        unit = self.ingredient.get_default_unit_display()
        return f"{self.ingredient.name}: {self.amount} {unit}"
