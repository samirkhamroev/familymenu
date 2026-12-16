"""Маршруты приложения recipes."""

from django.urls import path

from . import views

app_name = "recipes"

urlpatterns = [
    path("", views.RecipeListView.as_view(), name="recipes"),
    path("statistics/", views.recipe_statistics, name="statistics"),
    path("create/", views.RecipeCreateView.as_view(), name="recipe_create"),
    path(
        "<int:recipe_id>/edit/",
        views.RecipeUpdateView.as_view(),
        name="recipe_update",
    ),
    path(
        "<int:recipe_id>/archive/",
        views.recipe_archive,
        name="recipe_archive",
    ),
    path(
        "<int:recipe_id>/",
        views.RecipeDetailView.as_view(),
        name="detail",
    ),
]
