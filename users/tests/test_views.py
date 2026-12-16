"""Тесты представлений входа, выхода, регистрации, профиля и сброса пароля."""

import pytest
from django.core import mail
from django.urls import reverse

from users.models import User


@pytest.mark.views
@pytest.mark.auth
def test_login_page_opens(client, db):
    """Проверяет открытие страницы входа (db нужна для контекстного процессора блюд)."""
    response = client.get(reverse("users:login"))
    assert response.status_code == 200


@pytest.mark.views
@pytest.mark.auth
def test_user_can_login_and_wrong_password_rejected(client, user):
    """Проверяет успешный вход и отказ при неверном пароле."""
    bad_resp = client.post(
        reverse("users:login"),
        {"username": user.username, "password": "wrong_password"},
    )
    assert bad_resp.status_code == 200
    assert not bad_resp.wsgi_request.user.is_authenticated

    ok_resp = client.post(
        reverse("users:login"),
        {"username": user.username, "password": "test_password123"},
    )
    assert ok_resp.status_code == 302
    assert ok_resp.wsgi_request.user.is_authenticated


@pytest.mark.views
@pytest.mark.auth
def test_user_can_logout_via_post(authenticated_client):
    """Проверяет завершение пользовательской сессии методом POST."""
    response = authenticated_client.post(reverse("users:logout"))
    assert response.status_code == 302
    assert not response.wsgi_request.user.is_authenticated


@pytest.mark.views
@pytest.mark.auth
def test_registration_creates_user_and_redirects_to_register_done(client, db):
    """Проверяет полный цикл регистрации и переход на страницу подтверждения."""
    response = client.post(
        reverse("users:register"),
        {
            "username": "mama_anya",
            "name": "Анна Иванова",
            "email": "anna@example.com",
            "password1": "FamilyMenu2026!",
            "password2": "FamilyMenu2026!",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("users:register_done")

    created = User.objects.get(username="mama_anya")
    assert created.name == "Анна Иванова"
    assert created.check_password("FamilyMenu2026!")

    done_resp = client.get(reverse("users:register_done"))
    assert done_resp.status_code == 200


@pytest.mark.views
@pytest.mark.auth
def test_profile_opens_updates_own_data_and_keeps_username(
    authenticated_client, user
):
    """Проверяет открытие и сохранение профиля без возможности сменить username."""
    get_resp = authenticated_client.get(reverse("users:profile"))
    assert get_resp.status_code == 200
    assert get_resp.context["form"].instance == user

    post_resp = authenticated_client.post(
        reverse("users:profile"),
        {
            "name": "Обновлённое имя",
            "email": "updated@example.com",
            "family": user.family.pk if user.family else "",
            "username": "hacked_username",
        },
    )
    assert post_resp.status_code == 302
    user.refresh_from_db()
    assert user.name == "Обновлённое имя"
    assert user.email == "updated@example.com"
    assert user.username == "test_user"


@pytest.mark.views
@pytest.mark.auth
def test_anonymous_user_redirected_from_profile(client):
    """Проверяет перенаправление неавторизованного посетителя со страницы профиля."""
    response = client.get(reverse("users:profile"))
    assert response.status_code == 302
    assert response.url.startswith(reverse("users:login"))


@pytest.mark.views
@pytest.mark.auth
def test_password_reset_sends_email_with_reset_link(client, user):
    """Проверяет формирование письма со ссылкой восстановления пароля."""
    response = client.post(
        reverse("users:password_reset"),
        {"email": user.email},
    )
    assert response.status_code == 302
    assert response.url == reverse("users:password_reset_done")
    assert len(mail.outbox) == 1
    assert "/users/password-reset/" in mail.outbox[0].body
