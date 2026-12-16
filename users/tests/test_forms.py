"""Тесты форм регистрации и редактирования профиля (ПР14, ПР15)."""

import pytest

from users.forms import CustomUserCreationForm, UserProfileForm


@pytest.mark.forms
@pytest.mark.auth
def test_registration_form_valid_data(db):
    """Проверяет корректность данных регистрации."""
    form = CustomUserCreationForm(
        data={
            "username": "new_member",
            "name": "Новый участник семьи",
            "email": "new_member@example.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        }
    )
    assert form.is_valid()


@pytest.mark.forms
@pytest.mark.auth
def test_registration_form_rejects_different_passwords(db):
    """Проверяет отклонение формы при несовпадении паролей."""
    form = CustomUserCreationForm(
        data={
            "username": "new_member",
            "name": "Новый участник",
            "email": "new_member@example.com",
            "password1": "StrongPassword123!",
            "password2": "AnotherPassword123!",
        }
    )
    assert not form.is_valid()
    assert form.errors


@pytest.mark.forms
@pytest.mark.auth
def test_registration_form_rejects_existing_username_and_email(user):
    """Проверяет запрет повторного логина и повторного email (clean_email)."""
    same_login_form = CustomUserCreationForm(
        data={
            "username": user.username,
            "name": "Другой",
            "email": "unique_mail@example.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        }
    )
    assert not same_login_form.is_valid()
    assert "username" in same_login_form.errors

    same_email_form = CustomUserCreationForm(
        data={
            "username": "brand_new_login",
            "name": "Другой",
            "email": user.email,
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        }
    )
    assert not same_email_form.is_valid()
    assert "email" in same_email_form.errors


@pytest.mark.forms
@pytest.mark.auth
def test_registration_form_rejects_password_equal_to_username(db):
    """Проверяет собственное правило clean_password2 против совпадения с логином."""
    form = CustomUserCreationForm(
        data={
            "username": "UniqueChef2026!",
            "name": "Шеф",
            "email": "chef@example.com",
            "password1": "UniqueChef2026!",
            "password2": "UniqueChef2026!",
        }
    )
    assert not form.is_valid()
    assert "password2" in form.errors


@pytest.mark.forms
def test_profile_form_excludes_username(user):
    """Проверяет, что поле username отсутствует в форме редактирования профиля."""
    form = UserProfileForm(instance=user)
    assert "username" not in form.fields
    assert set(form.fields.keys()) == {"name", "email", "family"}
