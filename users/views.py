"""Представления регистрации, подтверждения регистрации и профиля пользователя (ПР14)."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from familymenu.utils import DataMixin

from .forms import CustomUserCreationForm, UserProfileForm
from .models import User


class RegisterView(DataMixin, CreateView):
    """Регистрация нового пользователя на основе CreateView."""

    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("users:register_done")
    title_page = "Регистрация пользователя"


class RegisterDoneView(DataMixin, TemplateView):
    """Страница подтверждения успешной регистрации."""

    template_name = "registration/register_done.html"
    title_page = "Регистрация завершена"


class ProfileUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Просмотр и редактирование собственного профиля пользователя."""

    model = User
    form_class = UserProfileForm
    template_name = "registration/profile.html"
    success_url = reverse_lazy("users:profile")
    title_page = "Мой профиль"

    def get_object(self, queryset=None):
        """Всегда возвращает объект текущего авторизованного пользователя."""
        return self.request.user
