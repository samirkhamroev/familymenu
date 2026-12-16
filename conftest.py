"""Общие фикстуры pytest для тестирования проекта «Семейное меню» (ПР15)."""

from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model

from dishes.models import Dish
from recipes.models import Ingredient, Recipe, RecipeIngredient
from users.models import Family

User = get_user_model()


@pytest.fixture
def family(db):
    """Создаёт тестовую семью."""
    return Family.objects.create(
        name="Семья Ивановых",
        invite_code="IVANOV-2026",
        description="Любимые домашние рецепты выходного дня.",
    )


@pytest.fixture
def user(db, family):
    """Создаёт первого тестового пользователя."""
    return User.objects.create_user(
        username="test_user",
        email="test_user@example.com",
        password="test_password123",
        name="Тестовый пользователь",
        family=family,
    )


@pytest.fixture
def another_user(db):
    """Создаёт второго тестового пользователя для проверки разграничения доступа."""
    return User.objects.create_user(
        username="another_user",
        email="another_user@example.com",
        password="test_password123",
        name="Другой пользователь",
    )


@pytest.fixture
def authenticated_client(user):
    """Возвращает отдельный тестовый клиент с авторизованным первым пользователем."""
    from django.test import Client

    auth_client = Client()
    auth_client.force_login(user)
    return auth_client


@pytest.fixture
def another_authenticated_client(another_user):
    """Возвращает отдельный тестовый клиент с авторизованным вторым пользователем."""
    from django.test import Client

    auth_client = Client()
    auth_client.force_login(another_user)
    return auth_client


@pytest.fixture
def dish(db, family):
    """Создаёт тестовое семейное блюдо."""
    return Dish.objects.create(
        name="Семейный борщ",
        category=Dish.Category.SOUP,
        cooking_time=60,
        description="Традиционный наваристый борщ со сметаной.",
        family=family,
    )


@pytest.fixture
def ingredient(db):
    """Создаёт тестовый ингредиент."""
    return Ingredient.objects.create(
        name="Свёкла",
        default_unit=Ingredient.Unit.GRAM,
    )


@pytest.fixture
def recipe(db, user, dish, ingredient):
    """Создаёт активный рецепт на завтрашнюю дату с одним ингредиентом."""
    created = Recipe.objects.create(
        title="Классический семейный борщ",
        dish=dish,
        author=user,
        planned_date=date.today() + timedelta(days=1),
        servings=4,
        cooking_time=60,
        instructions="1. Сварить бульон.\n2. Добавить овощи и свёклу.",
        status=Recipe.Status.ACTIVE,
    )
    RecipeIngredient.objects.create(
        recipe=created,
        ingredient=ingredient,
        amount=300,
        note="Натереть на крупной тёрке",
    )
    return created


@pytest.fixture
def another_user_recipe(db, another_user, dish):
    """Создаёт активный рецепт, принадлежащий второму пользователю."""
    return Recipe.objects.create(
        title="Рецепт другого пользователя",
        dish=dish,
        author=another_user,
        planned_date=date.today() + timedelta(days=5),
        servings=2,
        cooking_time=45,
        instructions="Пошаговое описание чужого рецепта.",
        status=Recipe.Status.ACTIVE,
    )


@pytest.fixture
def archived_recipe(db, user, dish):
    """Создаёт рецепт в архиве (не должен блокировать блюдо на выбранную дату)."""
    return Recipe.objects.create(
        title="Архивный вариант борща",
        dish=dish,
        author=user,
        planned_date=date.today() + timedelta(days=1),
        servings=4,
        cooking_time=50,
        instructions="Старый вариант приготовления.",
        status=Recipe.Status.ARCHIVED,
    )


@pytest.fixture
def draft_recipe(db, user, dish):
    """Создаёт черновик рецепта (не должен блокировать блюдо на выбранную дату)."""
    return Recipe.objects.create(
        title="Черновик борща",
        dish=dish,
        author=user,
        planned_date=date.today() + timedelta(days=1),
        servings=4,
        cooking_time=55,
        instructions="Черновые заметки.",
        status=Recipe.Status.DRAFT,
    )
