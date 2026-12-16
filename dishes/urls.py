"""Маршруты приложения dishes."""

from django.urls import path

from . import views

app_name = "dishes"

urlpatterns = [
    path("", views.DishListView.as_view(), name="list"),
    path("create/", views.DishCreateView.as_view(), name="create"),
    path("<slug:slug>/", views.DishDetailView.as_view(), name="detail"),
]
