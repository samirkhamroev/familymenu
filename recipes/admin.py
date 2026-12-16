"""Настройка административной панели для ингредиентов и рецептов."""

from django.contrib import admin

from .models import Ingredient, Recipe, RecipeIngredient


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 1
    autocomplete_fields = ("ingredient",)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "default_unit")
    list_display_links = ("id", "name")
    list_filter = ("default_unit",)
    search_fields = ("name",)
    ordering = ("name",)
    list_per_page = 25


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "dish",
        "author",
        "planned_date",
        "servings",
        "cooking_time",
        "status",
    )
    list_display_links = ("id", "title")
    list_filter = ("status", "planned_date", "dish__category")
    search_fields = ("title", "dish__name", "author__name", "author__username")
    list_select_related = ("dish", "author")
    date_hierarchy = "planned_date"
    autocomplete_fields = ("dish",)
    readonly_fields = ("created_at",)
    inlines = (RecipeIngredientInline,)
    ordering = ("-planned_date", "-id")
    list_per_page = 20
    actions = ("archive_recipes", "restore_recipes")

    @admin.action(description="Отправить выбранные рецепты в архив")
    def archive_recipes(self, request, queryset):
        updated = queryset.update(status=Recipe.Status.ARCHIVED)
        self.message_user(request, f"Переведено в архив рецептов: {updated}.")

    @admin.action(description="Восстановить выбранные рецепты в активные")
    def restore_recipes(self, request, queryset):
        updated = queryset.update(status=Recipe.Status.ACTIVE)
        self.message_user(request, f"Восстановлено активных рецептов: {updated}.")
