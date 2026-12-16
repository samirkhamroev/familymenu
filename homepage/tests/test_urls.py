"""Тесты маршрутов приложения homepage."""

from django.urls import reverse


def test_homepage_url():
    """Проверяет URL главной страницы."""
    assert reverse("index") == "/"


def test_about_url():
    """Проверяет URL страницы «О проекте»."""
    assert reverse("about") == "/about/"
