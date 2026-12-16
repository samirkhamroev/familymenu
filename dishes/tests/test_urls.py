"""Тесты маршрутов приложения dishes."""

from django.urls import reverse


def test_dishes_list_url():
    """Проверяет URL каталога блюд."""
    assert reverse("dishes:list") == "/dishes/"


def test_dish_create_url():
    """Проверяет URL создания блюда."""
    assert reverse("dishes:create") == "/dishes/create/"


def test_dish_detail_url():
    """Проверяет URL карточки блюда по slug."""
    url = reverse("dishes:detail", kwargs={"slug": "semeinyi-borshch"})
    assert url == "/dishes/semeinyi-borshch/"
