"""Представления главной страницы, страницы «О проекте» и страницы 404."""

from django.shortcuts import render
from django.views.generic import TemplateView

from familymenu.utils import DataMixin


class HomePageView(DataMixin, TemplateView):
    """Классовое представление главной страницы на основе TemplateView (ПР13)."""

    template_name = "homepage/index.html"
    title_page = "Главная страница"


class AboutPageView(DataMixin, TemplateView):
    """Классовое представление статичной страницы «О проекте» (ПР13)."""

    template_name = "homepage/about.html"
    title_page = "О проекте"
    extra_context = {
        "project_subtitle": (
            "Индивидуальный сквозной проект: система учёта семейных блюд и рецептов"
        ),
    }


def page_not_found(request, exception):
    """Пользовательский обработчик ошибки 404."""
    return render(
        request,
        "homepage/404.html",
        {"title": "Страница не найдена"},
        status=404,
    )
