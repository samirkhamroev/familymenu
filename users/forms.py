"""Формы входа, регистрации и редактирования профиля пользователя (ПР14)."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Family, User


class LoginForm(AuthenticationForm):
    """Форма входа, унаследованная от стандартной AuthenticationForm."""

    error_messages = {
        "invalid_login": "Неверное имя пользователя или пароль.",
        "inactive": "Эта учётная запись отключена.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Имя пользователя"
        self.fields["password"].label = "Пароль"


class CustomUserCreationForm(UserCreationForm):
    """Форма регистрации нового пользователя с обязательным email и проверками."""

    username = forms.CharField(
        label="Логин",
    )
    name = forms.CharField(
        label="Имя для отображения",
    )
    email = forms.EmailField(
        required=True,
        label="Электронная почта",
    )
    family = forms.ModelChoiceField(
        queryset=Family.objects.order_by("name"),
        required=False,
        empty_label="Без семьи (выбрать позже)",
        label="Семья",
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "name", "email", "family")

    field_order = [
        "username",
        "name",
        "email",
        "family",
        "password1",
        "password2",
    ]

    def clean_email(self):
        """Проверяет уникальность адреса электронной почты."""
        email = self.cleaned_data["email"].strip()
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Этот адрес электронной почты уже используется."
            )
        return email

    def clean_password2(self):
        """Дополняет проверку пароля запретом совпадения с логином."""
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError(
                self.error_messages["password_mismatch"],
                code="password_mismatch",
            )
        username = self.cleaned_data.get("username")
        if (
            username
            and password2
            and username.strip().lower() == password2.strip().lower()
        ):
            raise forms.ValidationError(
                "Пароль не должен совпадать с именем пользователя."
            )
        return password2


class UserProfileForm(forms.ModelForm):
    """Форма редактирования профиля (логин username намеренно исключён)."""

    class Meta:
        model = User
        fields = ("name", "email", "family")
        labels = {
            "name": "Имя для отображения",
            "email": "Электронная почта",
            "family": "Семья",
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        qs = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if email and qs.exists():
            raise forms.ValidationError(
                "Этот адрес электронной почты уже используется другим пользователем."
            )
        return email
