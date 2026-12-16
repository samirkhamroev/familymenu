"""Тесты моделей Recipe, Ingredient, RecipeIngredient и их методов."""

import pytest

from recipes.models import Recipe


@pytest.mark.models
def test_recipe_creation(recipe):
    """Проверяет создание рецепта и заполнение основных атрибутов."""
    assert recipe.pk is not None
    assert recipe.planned_date is not None
    assert recipe.status == Recipe.Status.ACTIVE
    assert recipe.author.username == "test_user"
    assert recipe.dish.name == "Семейный борщ"
    assert "Семейный борщ" in str(recipe)


@pytest.mark.models
def test_recipe_relations_and_ingredients(recipe, user, dish, ingredient):
    """Проверяет связи рецепта с пользователем, блюдом и ингредиентами."""
    assert recipe.author == user
    assert recipe.dish == dish
    assert ingredient in recipe.ingredients.all()
    usage = recipe.recipe_ingredients.first()
    assert usage is not None
    assert "Свёкла" in str(usage)


@pytest.mark.models
def test_recipe_archive_method_changes_status_without_deleting(recipe):
    """Проверяет, что метод archive() меняет статус на ARCHIVED и не удаляет запись."""
    pk = recipe.pk
    recipe.archive()
    recipe.refresh_from_db()
    assert Recipe.objects.filter(pk=pk).exists()
    assert recipe.status == Recipe.Status.ARCHIVED
