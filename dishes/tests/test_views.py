"""Тесты представлений каталога блюд и контекстного процессора."""

import pytest
from django.urls import reverse

from dishes.models import Dish


@pytest.mark.views
def test_dishes_list_opens(client, db):
    """Проверяет открытие страницы со списком блюд."""
    response = client.get(reverse("dishes:list"))
    assert response.status_code == 200


@pytest.mark.views
def test_dishes_list_contains_dish_and_context_processor(client, dish):
    """Проверяет передачу блюда в контекст представления и работу dish_context."""
    response = client.get(reverse("dishes:list"))
    assert response.status_code == 200
    assert dish in response.context["dishes"]
    assert response.context["dishes_count"] == 1
    assert response.context["site_name"] == "Семейное меню"


@pytest.mark.views
def test_dish_detail_opens_by_slug(client, dish):
    """Проверяет открытие карточки блюда по slug и заголовок из DataMixin."""
    response = client.get(
        reverse("dishes:detail", kwargs={"slug": dish.slug})
    )
    assert response.status_code == 200
    assert response.context["dish"] == dish
    assert response.context["title"] == f"Блюдо: {dish.name}"


@pytest.mark.views
def test_dish_create_requires_login_and_creates_dish(
    client, authenticated_client
):
    """Проверяет защиту создания блюда и успешное сохранение авторизованным пользователем."""
    anon_resp = client.get(reverse("dishes:create"))
    assert anon_resp.status_code == 302

    post_resp = authenticated_client.post(
        reverse("dishes:create"),
        {
            "name": "Домашние блины",
            "category": Dish.Category.BREAKFAST,
            "cooking_time": 25,
            "description": "Тонкие блины на молоке.",
        },
    )
    assert post_resp.status_code == 302
    assert Dish.objects.filter(name="Домашние блины").exists()
