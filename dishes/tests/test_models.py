"""Тесты модели семейного блюда Dish и связанных объектов."""

import pytest

from dishes.models import Dish


@pytest.mark.models
def test_dish_creation_and_slug(dish):
    """Проверяет сохранение блюда, автоматический slug и строковое представление."""
    assert dish.pk is not None
    assert dish.name == "Семейный борщ"
    assert str(dish) == "Семейный борщ"
    assert dish.slug == "semeinyi-borshch"
    assert dish.is_quick is False
    assert dish.is_fast_enough(60) is True
    assert dish.is_fast_enough(25) is False


@pytest.mark.models
def test_quick_dish_generated_field_and_unique_slug(db):
    """Проверяет GeneratedField is_quick и уникальность slug при одинаковом имени."""
    first = Dish.objects.create(name="Сырники", cooking_time=20)
    second = Dish.objects.create(name="Сырники", cooking_time=25)
    first.refresh_from_db()
    assert first.is_quick is True
    assert first.slug == "syrniki"
    assert second.slug == "syrniki-2"


@pytest.mark.models
def test_dish_recipe_relation(dish, recipe):
    """Проверяет связь между блюдом и его рецептами."""
    assert recipe.dish == dish
    assert recipe in dish.recipes.all()
