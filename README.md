# Семейное меню (`familymenu`) — система учёта семейных блюд и рецептов

Индивидуальный сквозной учебный веб-проект на базе **Python 3.12** и **Django 5.2**, реализующий предметную область «Система учёта семейных блюд» для защиты **Контрольной работы № 4** (ПР13, ПР14, ПР15).

---

## 1. Назначение и целевая аудитория

Приложение предназначено для членов семьи, которые хотят:
- вести общий каталог любимых домашних блюд с категориями, временем приготовления и фотографиями;
- планировать и хранить авторские пошаговые рецепты с точным составом ингредиентов и количеством порций;
- разграничивать личные рецепты и профили между пользователями, объединяя участников в семьи и назначая роли («Менеджеры семьи»).

---

## 2. Предметная область и сущности

| Сущность | Модель Django | Приложение | Основные поля и возможности |
|---|---|---|---|
| **Семья** | `Family` | `users` | `name`, `invite_code`, `description`, `created_at` |
| **Пользователь** | `User(AbstractUser)` | `users` | `username`, `name`, `email`, `family` (FK), хеширование пароля, группы и права |
| **Блюдо** | `Dish` | `dishes` | `name`, `slug` (автогенерация с `Unidecode`), `category` (`TextChoices`), `cooking_time`, `image`, `is_quick` (`GeneratedField`), `get_absolute_url()` |
| **Рецепт** | `Recipe` | `recipes` | `title`, `dish` (FK), `author` (FK на `AUTH_USER_MODEL`), `planned_date`, `servings`, `cooking_time`, `instructions`, `status` (`ACTIVE` / `DRAFT` / `ARCHIVED`), метод `archive()`, кастомное право `archive_any_recipe` |
| **Ингредиент** | `Ingredient` | `recipes` | `name`, `default_unit` (`TextChoices`) |
| **Состав рецепта** | `RecipeIngredient` | `recipes` | `recipe`, `ingredient`, `amount`, `note`, ограничение уникальности `unique_recipe_ingredient` |

---

## 3. Реализованный функционал по практическим работам 4 КР

### ПР13 — Представления на основе классов (CBV), пагинация и `DataMixin`
- `HomePageView` и `AboutPageView` на основе `TemplateView`.
- `DishListView` и `RecipeListView` на основе `ListView` с фильтрацией, сортировкой, динамическим контекстом (`get_context_data()`) и сохранением GET-параметров при пагинации через тег Django 5.2 `{% querystring %}`.
- `DishDetailView` (по `slug`) и `RecipeDetailView` (по `recipe_id` с `select_related` и `prefetch_related`) на основе `DetailView`.
- `DishCreateView`, `RecipeCreateView` и `RecipeUpdateView` на основе `CreateView` / `UpdateView` с проверкой бизнес-правил (запрет прошлых дат, запрет дублирования активного рецепта блюда на одну дату, исключение редактируемой записи через `.exclude(pk=...)`, inline-формсет ингредиентов).
- Общая примесь `DataMixin` в `familymenu/utils.py` (`title_page`, `paginate_by = 5`, `extra_context`, `get_mixin_context()`), подключённая первой после миксинов доступа.

### ПР14 — Пользователи, аутентификация, почта и разграничение доступа
- Кастомная модель `users.User(AbstractUser)`, подключённая через `AUTH_USER_MODEL = "users.User"`, и настройка `CustomUserAdmin` с `RecipeInline`.
- Вход (`LoginView` + кастомная `LoginForm(AuthenticationForm)`) и выход (`LogoutView` по POST с CSRF).
- Регистрация (`RegisterView(CreateView)` + `CustomUserCreationForm` с `clean_email()` и `clean_password2()`) и страница подтверждения `RegisterDoneView`.
- Профиль пользователя (`ProfileUpdateView` с `get_object() -> request.user`, логин `readonly`).
- Смена и восстановление пароля (`PasswordChangeView`, `PasswordResetView`, `PasswordResetConfirmView`) через файловый почтовый бэкенд (`sent_emails/`).
- Серверное разграничение доступа (`LoginRequiredMixin`, `@login_required`, `@require_POST`, фильтрация `get_queryset()` по `request.user` с ответом `404` на чужие рецепты, назначение `author = request.user` на сервере).
- Группа `Менеджеры семьи`, пользовательское разрешение `recipes.archive_any_recipe` и контекстный процессор `users.context_processors.navigation_context` (`is_manager`).

### ПР15 — Автоматизированное тестирование (`pytest` + `pytest-django`)
- Конфигурация `pytest.ini` и изолированные общие фикстуры в корневом `conftest.py`.
- 63 автоматизированных теста в пакетах `homepage/tests`, `dishes/tests`, `recipes/tests`, `users/tests` (модели, `RecipeQuerySet` с `@pytest.mark.parametrize`, формы, маршруты `reverse()`, представления, пагинация, отправка писем и защита чужих объектов).

---

## 4. Быстрый запуск проекта

```powershell
# 1. Активация виртуального окружения (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# 2. Применение миграций и наполнение демонстрационными данными
python manage.py migrate
python manage.py seed_demo

# 3. Запуск сервера разработки
python manage.py runserver
```

Откройте в браузере: http://127.0.0.1:8000/

### Демонстрационные учётные записи (после `seed_demo`)
- **Администратор (`/admin/`):** `admin` / `AdminPass123!`
- **Пользователь А (группа «Менеджеры семьи», 7 активных рецептов для проверки пагинации):** `anna` / `FamilyPass123!`
- **Пользователь Б (другая семья, для проверки ответа 404 на чужие рецепты):** `boris` / `FamilyPass123!`

---

## 5. Проверка качества кода и запуск автотестов

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
pytest -v
flake8 .
```
