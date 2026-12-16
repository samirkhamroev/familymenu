"""Контекстный процессор пользовательской навигации и ролей (ПР14)."""


def navigation_context(request):
    """Передаёт признак менеджера семьи во все шаблоны проекта."""
    return {
        "is_manager": (
            request.user.is_authenticated
            and (
                request.user.has_perm("recipes.change_recipe")
                or request.user.has_perm("recipes.archive_any_recipe")
            )
        ),
    }
