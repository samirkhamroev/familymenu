"""Представления рецептов и статистики (ПР13 + разграничение доступа ПР14)."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.db.models import Avg, Count, F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from dishes.models import Dish
from familymenu.utils import DataMixin

from .forms import RecipeFilterForm, RecipeForm, RecipeIngredientFormSet
from .models import Ingredient, Recipe


class RecipeListView(LoginRequiredMixin, DataMixin, ListView):
    """Классовое представление списка активных рецептов текущего пользователя.

    Наследует LoginRequiredMixin (ПР14) и DataMixin (ПР13: paginate_by = 5, title_page).
    """

    model = Recipe
    template_name = "recipes/recipe_list.html"
    context_object_name = "recipes"
    allow_empty = True
    title_page = "Список рецептов"
    extra_context = {
        "page_description": "Просмотр, фильтрация и планирование ваших активных семейных рецептов",
    }

    def get_queryset(self):
        """Формирует список активных рецептов текущего пользователя с учётом фильтров."""
        self.filter_form = RecipeFilterForm(self.request.GET or None)
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )

        self.planned_date = None
        self.dish_id = None
        self.sort = "date"

        if self.filter_valid:
            self.planned_date = self.filter_form.cleaned_data.get("date")
            selected_dish = self.filter_form.cleaned_data.get("dish")
            self.dish_id = selected_dish.pk if selected_dish else None
            self.sort = self.filter_form.cleaned_data.get("sort") or "date"

        # Выбираем только активные рецепты текущего авторизованного пользователя (ПР14).
        recipes = Recipe.objects.active().filter(author=self.request.user)

        if self.filter_valid:
            if self.planned_date:
                recipes = recipes.filter(planned_date=self.planned_date)
            if self.dish_id:
                recipes = recipes.filter(dish_id=self.dish_id)

        recipes = recipes.annotate(
            dish_name=F("dish__name"),
            dish_slug=F("dish__slug"),
            author_name=F("author__name"),
            ingredients_count=Count("recipe_ingredients"),
        )

        sort_fields = {
            "date": "planned_date",
            "dish": "dish__name",
            "time": "cooking_time",
        }
        sort_field = sort_fields.get(self.sort, "planned_date")
        recipes = recipes.order_by(sort_field, "id")

        return recipes.values(
            "id",
            "title",
            "planned_date",
            "servings",
            "cooking_time",
            "dish_name",
            "dish_slug",
            "author_name",
            "ingredients_count",
        )

    def get_context_data(self, **kwargs):
        """Дополняет контекст ListView формой фильтрации и общим счётчиком рецептов."""
        context = super().get_context_data(**kwargs)
        context["total_recipes"] = self.get_queryset().count()
        context["form"] = self.filter_form
        context["planned_date"] = self.planned_date
        context["selected_dish"] = self.dish_id
        context["sort"] = self.sort
        context["dishes"] = Dish.objects.order_by("name")

        if self.filter_form.is_bound and not self.filter_valid:
            context["error"] = "Проверьте введённые значения фильтров."
        else:
            context["error"] = None
        return context


class RecipeDetailView(LoginRequiredMixin, DataMixin, DetailView):
    """Карточка отдельного рецепта с предзагрузкой блюда, автора и ингредиентов."""

    model = Recipe
    template_name = "recipes/recipe_detail.html"
    context_object_name = "recipe"
    pk_url_kwarg = "recipe_id"

    def get_queryset(self):
        """Возвращает только рецепты текущего пользователя; чужие вернут 404."""
        return (
            Recipe.objects.filter(author=self.request.user)
            .select_related("dish", "author")
            .prefetch_related("recipe_ingredients__ingredient")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Рецепт № {self.object.pk}: {self.object.title}",
        )


class RecipeCreateView(LoginRequiredMixin, DataMixin, CreateView):
    """Создание нового семейного рецепта с назначением автора на сервере."""

    model = Recipe
    form_class = RecipeForm
    template_name = "recipes/recipe_form.html"
    context_object_name = "recipe"
    success_url = reverse_lazy("recipes:recipes")
    title_page = "Создание рецепта"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "ingredient_formset" not in context:
            if self.request.POST:
                context["ingredient_formset"] = RecipeIngredientFormSet(
                    self.request.POST
                )
            else:
                context["ingredient_formset"] = RecipeIngredientFormSet()
        return context

    def form_valid(self, form):
        dish = form.cleaned_data["dish"]
        planned_date = form.cleaned_data["planned_date"]

        is_occupied = (
            Recipe.objects.active()
            .filter(dish=dish, planned_date=planned_date)
            .exists()
        )
        if is_occupied:
            form.add_error(
                None,
                "Для выбранного блюда уже запланирован активный рецепт на эту дату.",
            )
            return self.form_invalid(form)

        # Если переданы данные inline-формсета ингредиентов — валидируем и сохраняем их.
        has_formset = "recipe_ingredients-TOTAL_FORMS" in self.request.POST
        formset = (
            RecipeIngredientFormSet(self.request.POST) if has_formset else None
        )
        if formset is not None and not formset.is_valid():
            return self.render_to_response(
                self.get_context_data(form=form, ingredient_formset=formset)
            )

        with transaction.atomic():
            # Назначаем владельца рецепта на стороне сервера.
            form.instance.author = self.request.user
            response = super().form_valid(form)
            if formset is not None:
                formset.instance = self.object
                formset.save()
        return response


class RecipeUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Редактирование собственного рецепта с исключением текущей записи из проверки."""

    model = Recipe
    form_class = RecipeForm
    template_name = "recipes/recipe_form.html"
    context_object_name = "recipe"
    pk_url_kwarg = "recipe_id"
    success_url = reverse_lazy("recipes:recipes")
    title_page = "Редактирование рецепта"

    def get_queryset(self):
        """Разрешает редактировать только собственные рецепты."""
        return Recipe.objects.filter(author=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "ingredient_formset" not in context:
            if self.request.POST:
                context["ingredient_formset"] = RecipeIngredientFormSet(
                    self.request.POST, instance=self.object
                )
            else:
                context["ingredient_formset"] = RecipeIngredientFormSet(
                    instance=self.object
                )
        return context

    def form_valid(self, form):
        dish = form.cleaned_data["dish"]
        planned_date = form.cleaned_data["planned_date"]

        is_occupied = (
            Recipe.objects.active()
            .filter(dish=dish, planned_date=planned_date)
            .exclude(pk=self.object.pk)
            .exists()
        )
        if is_occupied:
            form.add_error(
                None,
                "Для выбранного блюда уже запланирован активный рецепт на эту дату.",
            )
            return self.form_invalid(form)

        has_formset = "recipe_ingredients-TOTAL_FORMS" in self.request.POST
        formset = (
            RecipeIngredientFormSet(self.request.POST, instance=self.object)
            if has_formset
            else None
        )
        if formset is not None and not formset.is_valid():
            return self.render_to_response(
                self.get_context_data(form=form, ingredient_formset=formset)
            )

        with transaction.atomic():
            response = super().form_valid(form)
            if formset is not None:
                formset.save()
        return response


@login_required
@require_POST
def recipe_archive(request, recipe_id):
    """Переводит активный рецепт текущего пользователя в архив (аналог отмены брони)."""
    recipe = get_object_or_404(
        Recipe.objects.active(),
        pk=recipe_id,
        author=request.user,
    )
    recipe.archive()
    return redirect("recipes:recipes")


def recipe_statistics(request):
    """Общедоступная страница сводной статистики семейных блюд и рецептов."""
    dishes_stats = Dish.objects.annotate(
        total_recipes=Count("recipes"),
        active_recipes=Count(
            "recipes",
            filter=Q(recipes__status=Recipe.Status.ACTIVE),
        ),
        avg_cooking_time=Avg("recipes__cooking_time"),
    ).order_by("-active_recipes", "name")

    summary = {
        "total_dishes": Dish.objects.count(),
        "total_ingredients": Ingredient.objects.count(),
        "active_recipes": Recipe.objects.active().count(),
        "archived_recipes": Recipe.objects.archived().count(),
        "draft_recipes": Recipe.objects.drafts().count(),
    }

    return render(
        request,
        "recipes/statistics.html",
        {
            "title": "Статистика семейного меню",
            "dishes_stats": dishes_stats,
            "summary": summary,
        },
    )
