"""Тесты представлений, пагинации, статистики и разграничения доступа к рецептам."""

from datetime import date, timedelta

import pytest
from django.urls import reverse

from recipes.models import Recipe


@pytest.mark.views
def test_recipes_list_opens_for_authenticated_user(authenticated_client):
    """Проверяет открытие списка рецептов авторизованным пользователем."""
    response = authenticated_client.get(reverse("recipes:recipes"))
    assert response.status_code == 200
    assert response.context["title"] == "Список рецептов"


@pytest.mark.views
def test_recipes_list_contains_user_recipe_and_pagination(
    authenticated_client, user, dish
):
    """Проверяет отображение своих рецептов, пагинацию DataMixin (5 записей) и фильтры."""
    for idx in range(7):
        Recipe.objects.create(
            title=f"Рецепт дня №{idx + 1}",
            dish=dish,
            author=user,
            planned_date=date.today() + timedelta(days=idx + 1),
            servings=4,
            cooking_time=30 + idx,
            instructions="Пошаговое приготовление.",
            status=Recipe.Status.ACTIVE,
        )

    response = authenticated_client.get(reverse("recipes:recipes"))
    assert response.status_code == 200
    assert response.context["is_paginated"] is True
    assert len(response.context["recipes"]) == 5
    assert response.context["total_recipes"] == 7

    page2 = authenticated_client.get(reverse("recipes:recipes") + "?page=2")
    assert page2.status_code == 200
    assert len(page2.context["recipes"]) == 2


@pytest.mark.views
def test_recipe_detail_opens_and_404_for_missing(authenticated_client, recipe):
    """Проверяет открытие карточки собственного рецепта и 404 для несуществующего ID."""
    response = authenticated_client.get(
        reverse("recipes:detail", kwargs={"recipe_id": recipe.pk})
    )
    assert response.status_code == 200
    assert response.context["recipe"] == recipe

    missing = authenticated_client.get(
        reverse("recipes:detail", kwargs={"recipe_id": 99999})
    )
    assert missing.status_code == 404


@pytest.mark.views
def test_recipe_create_assigns_current_user_automatically(
    authenticated_client, user, another_user, dish
):
    """Проверяет автоматическое назначение текущего пользователя автором рецепта."""
    planned = date.today() + timedelta(days=12)
    response = authenticated_client.post(
        reverse("recipes:recipe_create"),
        {
            "dish": dish.pk,
            "title": "Новый авторский рецепт",
            "planned_date": planned,
            "servings": 3,
            "cooking_time": 35,
            "instructions": "1. Подготовить продукты.\n2. Приготовить.",
            # Попытка подменить автора через POST-данные игнорируется формой и сервером.
            "author": another_user.pk,
        },
    )
    assert response.status_code == 302
    created = Recipe.objects.get(title="Новый авторский рецепт")
    assert created.author == user


@pytest.mark.views
def test_recipe_update_preserves_owner_and_saves_changes(
    authenticated_client, user, recipe
):
    """Проверяет редактирование собственного рецепта и целостность связанных данных."""
    new_date = date.today() + timedelta(days=15)
    count_before = Recipe.objects.count()
    response = authenticated_client.post(
        reverse("recipes:recipe_update", kwargs={"recipe_id": recipe.pk}),
        {
            "dish": recipe.dish.pk,
            "title": "Обновлённый семейный борщ",
            "planned_date": new_date,
            "servings": 6,
            "cooking_time": 65,
            "instructions": recipe.instructions,
        },
    )
    assert response.status_code == 302
    recipe.refresh_from_db()
    assert Recipe.objects.count() == count_before
    assert recipe.title == "Обновлённый семейный борщ"
    assert recipe.planned_date == new_date
    assert recipe.author == user


@pytest.mark.views
@pytest.mark.auth
def test_user_sees_only_own_recipes(
    authenticated_client, recipe, another_user_recipe
):
    """Проверяет, что в списке рецептов нет записей других пользователей."""
    response = authenticated_client.get(reverse("recipes:recipes"))
    assert response.status_code == 200
    recipe_ids = [item["id"] for item in response.context["recipes"]]
    assert recipe.pk in recipe_ids
    assert another_user_recipe.pk not in recipe_ids


@pytest.mark.views
@pytest.mark.auth
def test_user_cannot_view_edit_or_archive_another_users_recipe(
    authenticated_client, another_user_recipe
):
    """Проверяет ответ 404 при просмотре, редактировании и архивации чужого рецепта."""
    detail_resp = authenticated_client.get(
        reverse("recipes:detail", kwargs={"recipe_id": another_user_recipe.pk})
    )
    assert detail_resp.status_code == 404

    edit_get = authenticated_client.get(
        reverse(
            "recipes:recipe_update",
            kwargs={"recipe_id": another_user_recipe.pk},
        )
    )
    assert edit_get.status_code == 404

    archive_post = authenticated_client.post(
        reverse(
            "recipes:recipe_archive",
            kwargs={"recipe_id": another_user_recipe.pk},
        )
    )
    another_user_recipe.refresh_from_db()
    assert archive_post.status_code == 404
    assert another_user_recipe.status == Recipe.Status.ACTIVE


@pytest.mark.views
def test_recipe_archive_http_methods_and_repeated_archive(
    authenticated_client, recipe, archived_recipe, draft_recipe
):
    """Проверяет запрет GET для архивации, успешный POST и защиту от повторной архивации."""
    archive_url = reverse(
        "recipes:recipe_archive", kwargs={"recipe_id": recipe.pk}
    )

    get_resp = authenticated_client.get(archive_url)
    recipe.refresh_from_db()
    assert get_resp.status_code == 405
    assert recipe.status == Recipe.Status.ACTIVE

    post_resp = authenticated_client.post(archive_url)
    recipe.refresh_from_db()
    assert post_resp.status_code == 302
    assert recipe.status == Recipe.Status.ARCHIVED

    # Повторная архивация уже архивного или чернового рецепта возвращает 404 без порчи данных.
    repeat_resp = authenticated_client.post(
        reverse(
            "recipes:recipe_archive",
            kwargs={"recipe_id": archived_recipe.pk},
        )
    )
    archived_recipe.refresh_from_db()
    assert repeat_resp.status_code == 404
    assert archived_recipe.status == Recipe.Status.ARCHIVED

    draft_resp = authenticated_client.post(
        reverse(
            "recipes:recipe_archive", kwargs={"recipe_id": draft_recipe.pk}
        )
    )
    draft_recipe.refresh_from_db()
    assert draft_resp.status_code == 404
    assert draft_recipe.status == Recipe.Status.DRAFT


@pytest.mark.views
@pytest.mark.auth
def test_anonymous_user_redirected_from_protected_recipe_pages(client, recipe):
    """Проверяет перенаправление анонимного посетителя на страницу входа."""
    urls = [
        reverse("recipes:recipes"),
        reverse("recipes:detail", kwargs={"recipe_id": recipe.pk}),
        reverse("recipes:recipe_create"),
        reverse("recipes:recipe_update", kwargs={"recipe_id": recipe.pk}),
    ]
    for target_url in urls:
        resp = client.get(target_url)
        assert resp.status_code == 302
        assert resp.url.startswith(reverse("users:login"))


@pytest.mark.views
def test_recipe_statistics_opens_for_anonymous_and_authenticated(
    client, authenticated_client, recipe, archived_recipe
):
    """Проверяет доступность страницы статистики для всех посетителей."""
    anon_resp = client.get(reverse("recipes:statistics"))
    assert anon_resp.status_code == 200
    assert anon_resp.context["summary"]["active_recipes"] == 1
    assert anon_resp.context["summary"]["archived_recipes"] == 1

    auth_resp = authenticated_client.get(reverse("recipes:statistics"))
    assert auth_resp.status_code == 200
