"""Тесты валидации и бизнес-правил формы RecipeForm (ПР15)."""

from datetime import date, timedelta

import pytest

from recipes.forms import RecipeForm


@pytest.mark.forms
def test_recipe_form_valid_data(dish):
    """Проверяет принятие корректных данных нового рецепта на будущую дату."""
    planned_date = date.today() + timedelta(days=1)
    form = RecipeForm(
        data={
            "dish": dish.pk,
            "title": "Воскресный борщ",
            "planned_date": planned_date,
            "servings": 4,
            "cooking_time": 55,
            "instructions": "Подробное описание приготовления.",
        }
    )
    assert form.is_valid()
    assert form.cleaned_data["planned_date"] == planned_date
    assert form.cleaned_data["dish"] == dish


@pytest.mark.forms
def test_recipe_form_rejects_past_date(dish):
    """Проверяет запрет планирования рецепта на прошедшую дату."""
    past_date = date.today() - timedelta(days=1)
    form = RecipeForm(
        data={
            "dish": dish.pk,
            "title": "Прошлогодний суп",
            "planned_date": past_date,
            "servings": 4,
            "cooking_time": 40,
            "instructions": "Шаги.",
        }
    )
    assert not form.is_valid()
    assert "planned_date" in form.errors


@pytest.mark.forms
def test_recipe_form_rejects_occupied_dish_on_same_date(recipe):
    """Проверяет запрет повторного активного рецепта для того же блюда на ту же дату."""
    form = RecipeForm(
        data={
            "dish": recipe.dish.pk,
            "title": "Дубликат рецепта на ту же дату",
            "planned_date": recipe.planned_date,
            "servings": 4,
            "cooking_time": 45,
            "instructions": "Шаги.",
        }
    )
    assert not form.is_valid()
    assert form.errors


@pytest.mark.forms
def test_recipe_form_accepts_dish_when_previous_is_archived(archived_recipe):
    """Проверяет, что архивный рецепт не блокирует планирование на ту же дату."""
    form = RecipeForm(
        data={
            "dish": archived_recipe.dish.pk,
            "title": "Новый рецепт вместо архивного",
            "planned_date": archived_recipe.planned_date,
            "servings": 4,
            "cooking_time": 50,
            "instructions": "Шаги.",
        }
    )
    assert form.is_valid()


@pytest.mark.forms
def test_recipe_form_accepts_dish_when_previous_is_draft(draft_recipe):
    """Проверяет, что черновик не блокирует планирование активного рецепта."""
    form = RecipeForm(
        data={
            "dish": draft_recipe.dish.pk,
            "title": "Активный рецепт поверх черновика",
            "planned_date": draft_recipe.planned_date,
            "servings": 4,
            "cooking_time": 50,
            "instructions": "Шаги.",
        }
    )
    assert form.is_valid()


@pytest.mark.forms
def test_recipe_form_accepts_current_recipe_data_on_edit(recipe):
    """Проверяет редактирование рецепта без изменения блюда и даты (exclude(pk=...))."""
    form = RecipeForm(
        data={
            "dish": recipe.dish.pk,
            "title": "Обновлённое название рецепта",
            "planned_date": recipe.planned_date,
            "servings": 6,
            "cooking_time": recipe.cooking_time,
            "instructions": recipe.instructions,
        },
        instance=recipe,
    )
    assert form.is_valid()
