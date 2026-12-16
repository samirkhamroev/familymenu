"""Вспомогательные классы и примеси для представлений проекта (ПР13)."""


class DataMixin:
    """Унифицирует формирование заголовка страницы, пагинации и контекста."""

    # Заголовок страницы по умолчанию.
    title_page = None

    # Количество записей на странице для классов-списков.
    paginate_by = 5

    # Дополнительные статические данные для шаблона.
    extra_context = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Создаём собственный словарь экземпляра, чтобы не мутировать атрибут класса.
        self.extra_context = dict(self.extra_context)
        if self.title_page:
            self.extra_context["title"] = self.title_page

    def get_mixin_context(self, context, **kwargs):
        """Добавляет заголовок страницы и переданные именованные параметры в контекст."""
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context
