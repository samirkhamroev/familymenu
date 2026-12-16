"""Тесты классовых представлений приложения homepage (TemplateView)."""

import pytest
from django.urls import reverse


@pytest.mark.views
def test_homepage_opens(client, db):
    """Проверяет успешное открытие главной страницы."""
    response = client.get(reverse("index"))
    assert response.status_code == 200
    assert response.context["title"] == "Главная страница"


@pytest.mark.views
def test_homepage_uses_correct_template(client, db):
    """Проверяет использование шаблона главной страницы."""
    response = client.get(reverse("index"))
    assert response.status_code == 200
    assert "homepage/index.html" in [t.name for t in response.templates]


@pytest.mark.views
def test_about_page_opens(client, db):
    """Проверяет открытие статичной страницы «О проекте» и передачу контекста."""
    response = client.get(reverse("about"))
    assert response.status_code == 200
    assert "homepage/about.html" in [t.name for t in response.templates]
    assert response.context["title"] == "О проекте"
    assert "project_subtitle" in response.context
