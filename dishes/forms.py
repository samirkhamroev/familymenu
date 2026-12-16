"""Формы каталога блюд и загрузки фотографий."""

from django import forms

from .models import Dish


class DishFilterForm(forms.Form):
    """Форма GET-фильтрации и поиска блюд в каталоге."""

    q = forms.CharField(
        required=False,
        label="Поиск блюда",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Например, борщ или сырники",
                "class": "form-control",
            }
        ),
    )
    category = forms.ChoiceField(
        required=False,
        label="Категория",
        choices=[("", "Все категории")] + list(Dish.Category.choices),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    max_time = forms.IntegerField(
        required=False,
        min_value=1,
        label="Макс. время (мин)",
        widget=forms.NumberInput(
            attrs={"placeholder": "До, мин", "class": "form-control"}
        ),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=[
            ("name", "По названию"),
            ("time", "По времени готовки"),
            ("category", "По категории"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )


class DishForm(forms.ModelForm):
    """Модельная форма добавления блюда с поддержкой загрузки изображения."""

    class Meta:
        model = Dish
        fields = ("name", "category", "cooking_time", "description", "image")
        labels = {
            "name": "Название блюда",
            "category": "Категория",
            "cooking_time": "Время приготовления (мин)",
            "description": "Описание блюда",
            "image": "Фотография блюда",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "cooking_time": forms.NumberInput(
                attrs={"class": "form-control", "min": 1}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_cooking_time(self):
        cooking_time = self.cleaned_data["cooking_time"]
        if cooking_time <= 0:
            raise forms.ValidationError(
                "Время приготовления должно быть больше нуля."
            )
        return cooking_time
