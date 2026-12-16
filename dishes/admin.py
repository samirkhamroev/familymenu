"""Настройка административной панели для семейных блюд."""

from django.contrib import admin

from .models import Dish


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "category",
        "cooking_time",
        "is_quick",
        "family",
        "active_recipes_count",
    )
    list_display_links = ("id", "name")
    list_editable = ("category", "cooking_time")
    list_filter = ("category", "is_quick", "family")
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("is_quick",)
    list_select_related = ("family",)
    ordering = ("name",)
    list_per_page = 20
    view_on_site = True

    @admin.display(description="Активных рецептов")
    def active_recipes_count(self, obj):
        return obj.recipes.active().count()
