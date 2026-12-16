"""Тесты маршрутов приложения recipes."""

from django.urls import reverse


def test_recipes_list_url():
    """Проверяет URL списка рецептов."""
    assert reverse("recipes:recipes") == "/recipes/"


def test_recipe_detail_url():
    """Проверяет URL карточки отдельного рецепта."""
    assert (
        reverse("recipes:detail", kwargs={"recipe_id": 1}) == "/recipes/1/"
    )


def test_recipe_create_update_archive_urls():
    """Проверяет URL создания, редактирования, архивации и статистики."""
    assert reverse("recipes:recipe_create") == "/recipes/create/"
    assert (
        reverse("recipes:recipe_update", kwargs={"recipe_id": 3})
        == "/recipes/3/edit/"
    )
    assert (
        reverse("recipes:recipe_archive", kwargs={"recipe_id": 3})
        == "/recipes/3/archive/"
    )
    assert reverse("recipes:statistics") == "/recipes/statistics/"
