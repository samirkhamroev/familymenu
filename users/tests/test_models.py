"""Тесты моделей User, Family, групп и разрешений (ПР14, ПР15)."""

import pytest
from django.contrib.auth.models import Group, Permission


@pytest.mark.models
@pytest.mark.auth
def test_user_creation_and_family_relation(user, family):
    """Проверяет создание пользователя и его связь с семьёй."""
    assert user.pk is not None
    assert user.username == "test_user"
    assert user.email == "test_user@example.com"
    assert user.name == "Тестовый пользователь"
    assert user.family == family
    assert user in family.members.all()
    assert str(family) == "Семья Ивановых"


@pytest.mark.models
@pytest.mark.auth
def test_user_password_is_hashed(user):
    """Проверяет хранение пароля в хешированном виде."""
    assert user.password != "test_password123"
    assert user.check_password("test_password123")


@pytest.mark.models
def test_user_str(user):
    """Проверяет строковое представление пользователя (возвращает name)."""
    assert str(user) == user.name


@pytest.mark.auth
def test_groups_and_custom_permission_management(user, another_user):
    """Проверяет группу «Менеджеры семьи», право archive_any_recipe и управление из кода."""
    managers, _ = Group.objects.get_or_create(name="Менеджеры семьи")
    perm_change = Permission.objects.get(
        codename="change_recipe",
        content_type__app_label="recipes",
    )
    perm_archive = Permission.objects.get(
        codename="archive_any_recipe",
        content_type__app_label="recipes",
    )
    managers.permissions.add(perm_change, perm_archive)

    user.groups.add(managers)
    user.refresh_from_db()

    assert user.has_perm("recipes.change_recipe") is True
    assert user.has_perm("recipes.archive_any_recipe") is True
    assert another_user.has_perm("recipes.archive_any_recipe") is False

    # Индивидуальное добавление и удаление права через user_permissions
    another_user.user_permissions.add(perm_archive)
    another_user = type(another_user).objects.get(pk=another_user.pk)
    assert another_user.has_perm("recipes.archive_any_recipe") is True

    another_user.user_permissions.remove(perm_archive)
    another_user = type(another_user).objects.get(pk=another_user.pk)
    assert another_user.has_perm("recipes.archive_any_recipe") is False
