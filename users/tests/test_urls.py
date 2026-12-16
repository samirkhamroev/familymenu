"""Тесты маршрутов пользовательской подсистемы users."""

from django.urls import reverse


def test_users_auth_and_profile_urls():
    """Проверяет разрешение всех маршрутов приложения users."""
    assert reverse("users:login") == "/users/login/"
    assert reverse("users:logout") == "/users/logout/"
    assert reverse("users:register") == "/users/register/"
    assert reverse("users:register_done") == "/users/register-done/"
    assert reverse("users:profile") == "/users/profile/"
    assert reverse("users:password_change") == "/users/password-change/"
    assert reverse("users:password_reset") == "/users/password-reset/"
