"""Формы рецептов, фильтрации списка и состава ингредиентов (ПР11, ПР13, ПР14, ПР15)."""

from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone

from dishes.models import Dish

from .models import Recipe, RecipeIngredient


class RecipeFilterForm(forms.Form):
    """Форма фильтрации и сортировки списка рецептов текущего пользователя.

    После разграничения доступа (ПР14, п. 5.1.8) поле выбора пользователя
    и сортировка по пользователю исключены: каждый видит только свои рецепты.
    """

    date = forms.DateField(
        required=False,
        label="Дата приготовления",
        widget=forms.DateInput(
            attrs={"type": "date", "class": "form-control"}
        ),
    )
    dish = forms.ModelChoiceField(
        queryset=Dish.objects.order_by("name"),
        required=False,
        label="Блюдо",
        empty_label="Все блюда",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("date", "По дате"),
            ("dish", "По блюду"),
            ("time", "По времени готовки"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class RecipeForm(forms.ModelForm):
    """Модельная форма создания и редактирования семейного рецепта.

    Владелец (author) исключён из формы и назначается на сервере через request.user.
    """

    class Meta:
        model = Recipe
        fields = [
            "dish",
            "title",
            "planned_date",
            "servings",
            "cooking_time",
            "instructions",
        ]
        labels = {
            "dish": "Блюдо",
            "title": "Название рецепта",
            "planned_date": "Дата приготовления в меню",
            "servings": "Количество порций",
            "cooking_time": "Время приготовления (мин)",
            "instructions": "Пошаговый рецепт",
        }
        widgets = {
            "dish": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Например: Бабушкин воскресный борщ",
                }
            ),
            "planned_date": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-control",
                }
            ),
            "servings": forms.NumberInput(
                attrs={"class": "form-control", "min": 1}
            ),
            "cooking_time": forms.NumberInput(
                attrs={"class": "form-control", "min": 1}
            ),
            "instructions": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 5,
                    "placeholder": "Опишите шаги приготовления...",
                }
            ),
        }

    def clean_planned_date(self):
        """Запрещает планировать приготовление рецепта на прошедшую дату."""
        planned_date = self.cleaned_data["planned_date"]
        today = timezone.localdate()
        if planned_date < today:
            raise forms.ValidationError(
                "Нельзя запланировать приготовление рецепта на прошедшую дату."
            )
        return planned_date

    def clean_cooking_time(self):
        cooking_time = self.cleaned_data["cooking_time"]
        if cooking_time <= 0:
            raise forms.ValidationError(
                "Время приготовления должно быть больше нуля."
            )
        return cooking_time

    def clean(self):
        """Проверяет отсутствие другого активного рецепта этого блюда на выбранную дату."""
        cleaned_data = super().clean()
        dish = cleaned_data.get("dish")
        planned_date = cleaned_data.get("planned_date")

        if dish and planned_date:
            conflicts = Recipe.objects.active().filter(
                dish=dish,
                planned_date=planned_date,
            )
            # При редактировании исключаем текущую запись из проверки конфликтов.
            if self.instance.pk:
                conflicts = conflicts.exclude(pk=self.instance.pk)

            if conflicts.exists():
                raise forms.ValidationError(
                    "Для выбранного блюда уже запланирован активный рецепт на эту дату."
                )

        return cleaned_data


RecipeIngredientFormSet = inlineformset_factory(
    Recipe,
    RecipeIngredient,
    fields=("ingredient", "amount", "note"),
    extra=2,
    can_delete=True,
    widgets={
        "ingredient": forms.Select(attrs={"class": "form-select"}),
        "amount": forms.NumberInput(
            attrs={"class": "form-control", "step": "0.5", "min": "0.01"}
        ),
        "note": forms.TextInput(
            attrs={"class": "form-control", "placeholder": "По желанию"}
        ),
    },
)
