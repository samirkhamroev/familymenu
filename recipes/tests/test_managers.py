"""Тесты пользовательского менеджера и RecipeQuerySet с параметризацией (ПР15)."""

from datetime import date, timedelta

import pytest

from recipes.models import Recipe


@pytest.mark.models
def test_active_manager_returns_only_active_recipes(
    recipe, archived_recipe, draft_recipe
):
    """Проверяет, что active() включает активные и исключает архивные и черновики."""
    active_recipes = Recipe.objects.active()
    assert recipe in active_recipes
    assert archived_recipe not in active_recipes
    assert draft_recipe not in active_recipes


@pytest.mark.models
def test_archived_and_drafts_managers(archived_recipe, draft_recipe):
    """Проверяет методы archived() и drafts()."""
    assert archived_recipe in Recipe.objects.archived()
    assert draft_recipe in Recipe.objects.drafts()


@pytest.mark.models
@pytest.mark.parametrize(
    "status, method_name, expected",
    [
        pytest.param(Recipe.Status.ACTIVE, "active", True, id="active-in-active"),
        pytest.param(
            Recipe.Status.ARCHIVED, "active", False, id="archived-not-in-active"
        ),
        pytest.param(
            Recipe.Status.DRAFT, "active", False, id="draft-not-in-active"
        ),
        pytest.param(
            Recipe.Status.ARCHIVED,
            "archived",
            True,
            id="archived-in-archived",
        ),
        pytest.param(
            Recipe.Status.DRAFT, "drafts", True, id="draft-in-drafts"
        ),
    ],
)
def test_manager_filtering_by_status_parametrized(
    db, user, dish, status, method_name, expected
):
    """Параметризованный тест фильтрации рецептов менеджером по статусу."""
    obj = Recipe.objects.create(
        title=f"Тест {status}",
        dish=dish,
        author=user,
        planned_date=date.today() + timedelta(days=3),
        servings=2,
        cooking_time=20,
        instructions="Шаги приготовления.",
        status=status,
    )
    qs = getattr(Recipe.objects, method_name)()
    assert (obj in qs) is expected


@pytest.mark.models
def test_for_date_filters_by_selected_date(recipe):
    """Проверяет метод for_date() для совпадающей и другой даты."""
    selected_date = recipe.planned_date
    another_date = selected_date + timedelta(days=1)
    assert recipe in Recipe.objects.for_date(selected_date)
    assert recipe not in Recipe.objects.for_date(another_date)


@pytest.mark.models
def test_active_recipe_occupies_dish_on_date_while_archived_and_draft_do_not(
    user, dish
):
    """Проверяет цепочку active().for_date().for_dish() для занятости блюда в меню."""
    target_date = date.today() + timedelta(days=10)
    archived = Recipe.objects.create(
        title="Старый рецепт",
        dish=dish,
        author=user,
        planned_date=target_date,
        instructions="...",
        status=Recipe.Status.ARCHIVED,
    )
    draft = Recipe.objects.create(
        title="Черновик",
        dish=dish,
        author=user,
        planned_date=target_date,
        instructions="...",
        status=Recipe.Status.DRAFT,
    )
    assert (
        not Recipe.objects.active()
        .for_date(archived.planned_date)
        .for_dish(dish)
        .exists()
    )
    assert (
        not Recipe.objects.active()
        .for_date(draft.planned_date)
        .for_dish(dish)
        .exists()
    )

    Recipe.objects.create(
        title="Активный рецепт",
        dish=dish,
        author=user,
        planned_date=target_date,
        instructions="...",
        status=Recipe.Status.ACTIVE,
    )
    assert (
        Recipe.objects.active()
        .for_date(target_date)
        .for_dish(dish)
        .exists()
    )
