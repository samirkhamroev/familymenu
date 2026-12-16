"""Классовые представления каталога блюд (ПР13)."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView

from familymenu.utils import DataMixin
from recipes.models import Recipe

from .forms import DishFilterForm, DishForm
from .models import Dish


class DishListView(DataMixin, ListView):
    """Список семейных блюд с поиском, фильтрацией, сортировкой и пагинацией."""

    model = Dish
    template_name = "dishes/dish_list.html"
    context_object_name = "dishes"
    paginate_by = 6
    title_page = "Каталог семейных блюд"
    extra_context = {
        "page_description": "Любимые блюда семьи с фильтрацией по категориям и времени готовки",
    }

    def get_queryset(self):
        self.filter_form = DishFilterForm(self.request.GET or None)
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )

        qs = Dish.objects.select_related("family").annotate(
            active_recipes_count=Count(
                "recipes",
                filter=Q(recipes__status=Recipe.Status.ACTIVE),
            )
        )

        sort_key = "name"
        if self.filter_valid:
            query = self.filter_form.cleaned_data.get("q")
            category = self.filter_form.cleaned_data.get("category")
            max_time = self.filter_form.cleaned_data.get("max_time")
            sort_key = self.filter_form.cleaned_data.get("sort") or "name"

            if query:
                qs = qs.filter(
                    Q(name__icontains=query) | Q(description__icontains=query)
                )
            if category:
                qs = qs.filter(category=category)
            if max_time:
                qs = qs.filter(cooking_time__lte=max_time)

        sort_fields = {
            "name": "name",
            "time": "cooking_time",
            "category": "category",
        }
        return qs.order_by(sort_fields.get(sort_key, "name"), "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["total_dishes"] = self.get_queryset().count()
        return context


class DishDetailView(DataMixin, DetailView):
    """Карточка отдельного блюда по строковому идентификатору slug (ПР13)."""

    model = Dish
    template_name = "dishes/dish_detail.html"
    context_object_name = "dish"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Dish.objects.select_related("family")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_recipes = []
        if self.request.user.is_authenticated:
            user_recipes = (
                self.object.recipes.active()
                .filter(author=self.request.user)
                .select_related("author")
            )
        return self.get_mixin_context(
            context,
            title=f"Блюдо: {self.object.name}",
            user_recipes=user_recipes,
        )


class DishCreateView(LoginRequiredMixin, DataMixin, CreateView):
    """Добавление нового блюда в каталог с возможностью загрузки фотографии."""

    model = Dish
    form_class = DishForm
    template_name = "dishes/dish_form.html"
    success_url = reverse_lazy("dishes:list")
    title_page = "Добавление блюда"

    def form_valid(self, form):
        if self.request.user.family and not form.instance.family:
            form.instance.family = self.request.user.family
        return super().form_valid(form)
