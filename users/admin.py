"""Настройка административной панели для семей и пользователей (ПР14)."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from recipes.models import Recipe

from .models import Family, User


class RecipeInline(admin.TabularInline):
    model = Recipe
    extra = 0
    fields = ("title", "dish", "planned_date", "status")
    readonly_fields = ("created_at",)
    show_change_link = True


@admin.register(Family)
class FamilyAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "invite_code", "members_count", "created_at")
    list_display_links = ("id", "name")
    search_fields = ("name", "invite_code")
    ordering = ("name",)
    list_per_page = 20

    @admin.display(description="Участников")
    def members_count(self, obj):
        return obj.members.count()


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = (
        "id",
        "username",
        "name",
        "email",
        "family",
        "is_staff",
        "is_active",
    )
    list_display_links = ("id", "username", "name")
    list_filter = ("is_staff", "is_active", "family", "groups")
    search_fields = ("username", "name", "email")
    ordering = ("name", "username")
    list_per_page = 20
    inlines = (RecipeInline,)

    fieldsets = UserAdmin.fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": ("name", "family"),
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Дополнительная информация",
            {
                "fields": ("name", "email", "family"),
            },
        ),
    )
