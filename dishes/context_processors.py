"""Шаблонный контекстный процессор каталога блюд."""

from .models import Dish


def dish_context(request):
    """Передаёт название сайта и общее количество блюд в каждый шаблон."""
    return {
        "site_name": "Семейное меню",
        "dishes_count": Dish.objects.count(),
    }
