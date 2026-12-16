"""Management-команда наполнения базы демонстрационными данными для защиты 4 КР."""

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from dishes.models import Dish
from recipes.models import Ingredient, Recipe, RecipeIngredient
from users.models import Family

User = get_user_model()


class Command(BaseCommand):
    help = "Наполняет базу демо-семьями, пользователями, группой прав, блюдами и рецептами."

    def handle(self, *args, **options):
        family_ivanov, _ = Family.objects.get_or_create(
            invite_code="IVANOV-HOME",
            defaults={
                "name": "Семья Ивановых",
                "description": "Любимые домашние рецепты на будни и праздники.",
            },
        )
        family_petrov, _ = Family.objects.get_or_create(
            invite_code="PETROV-HOME",
            defaults={
                "name": "Семья Петровых",
                "description": "Быстрые семейные ужины и выпечка.",
            },
        )

        # Суперпользователь административной панели
        admin_user, created_admin = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@familymenu.local",
                "name": "Администратор системы",
                "family": family_ivanov,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created_admin:
            admin_user.set_password("AdminPass123!")
            admin_user.save()

        # Группа «Менеджеры семьи» с правами (ПР14, п. 5.1.10)
        managers_group, _ = Group.objects.get_or_create(
            name="Менеджеры семьи"
        )
        perms = Permission.objects.filter(
            content_type__app_label="recipes",
            codename__in=[
                "view_recipe",
                "change_recipe",
                "archive_any_recipe",
            ],
        )
        managers_group.permissions.set(perms)

        # Пользователь А (менеджер семьи, у него >6 активных рецептов для показа пагинации)
        user_anna, created_a = User.objects.get_or_create(
            username="anna",
            defaults={
                "email": "anna@familymenu.local",
                "name": "Анна Иванова",
                "family": family_ivanov,
            },
        )
        if created_a:
            user_anna.set_password("FamilyPass123!")
            user_anna.save()
        user_anna.groups.add(managers_group)

        # Пользователь Б (обычный пользователь из другой семьи для проверки 404 на чужие записи)
        user_boris, created_b = User.objects.get_or_create(
            username="boris",
            defaults={
                "email": "boris@familymenu.local",
                "name": "Борис Петров",
                "family": family_petrov,
            },
        )
        if created_b:
            user_boris.set_password("FamilyPass123!")
            user_boris.save()

        # Ингредиенты
        ingredients_spec = [
            ("Говядина на кости", Ingredient.Unit.GRAM),
            ("Свёкла", Ingredient.Unit.GRAM),
            ("Картофель", Ingredient.Unit.GRAM),
            ("Капуста белокочанная", Ingredient.Unit.GRAM),
            ("Творог 9%", Ingredient.Unit.GRAM),
            ("Куриное яйцо", Ingredient.Unit.PCS),
            ("Пшеничная мука", Ingredient.Unit.GRAM),
            ("Куриное филе", Ingredient.Unit.GRAM),
            ("Рис круглозёрный", Ingredient.Unit.GRAM),
            ("Яблоки", Ingredient.Unit.GRAM),
            ("Молоко", Ingredient.Unit.ML),
            ("Сметана", Ingredient.Unit.TBSP),
        ]
        ing_map = {}
        for ing_name, unit in ingredients_spec:
            ing_obj, _ = Ingredient.objects.get_or_create(
                name=ing_name, defaults={"default_unit": unit}
            )
            ing_map[ing_name] = ing_obj

        # Каталог блюд (7 блюд — чтобы работала пагинация и в каталоге блюд)
        dishes_spec = [
            (
                "Домашний борщ",
                Dish.Category.SOUP,
                75,
                "Наваристый семейный борщ на говяжьем бульоне со сметаной.",
            ),
            (
                "Творожные сырники",
                Dish.Category.BREAKFAST,
                20,
                "Нежные утренние сырники с золотистой корочкой.",
            ),
            (
                "Куриный плов по-домашнему",
                Dish.Category.MAIN,
                50,
                "Ароматный рассыпчатый рис с куриным филе и специями.",
            ),
            (
                "Яблочная шарлотка",
                Dish.Category.BAKERY,
                45,
                "Воздушный бисквитный пирог с кислыми яблоками.",
            ),
            (
                "Тонкие блины на молоке",
                Dish.Category.BREAKFAST,
                25,
                "Традиционные воскресные блинчики для всей семьи.",
            ),
            (
                "Овощной салат по-деревенски",
                Dish.Category.SALAD,
                15,
                "Лёгкий салат со свежими овощами и зеленью.",
            ),
            (
                "Домашний ягодный компот",
                Dish.Category.DRINK,
                20,
                "Освежающий напиток к семейному обеду.",
            ),
        ]
        dish_map = {}
        for d_name, d_cat, d_time, d_desc in dishes_spec:
            d_obj, _ = Dish.objects.get_or_create(
                name=d_name,
                defaults={
                    "category": d_cat,
                    "cooking_time": d_time,
                    "description": d_desc,
                    "family": family_ivanov,
                },
            )
            dish_map[d_name] = d_obj

        today = date.today()

        # 7 активных рецептов Анны (покажет 2 страницы при paginate_by = 5) + 1 архивный
        anna_recipes = [
            (
                "Воскресный бабушкин борщ",
                "Домашний борщ",
                today + timedelta(days=1),
                6,
                75,
                Recipe.Status.ACTIVE,
                "1. Сварить бульон из говядины.\n"
                "2. Тушить свёклу.\n"
                "3. Собрать борщ и подать со сметаной.",
                [
                    ("Говядина на кости", 600),
                    ("Свёкла", 300),
                    ("Картофель", 400),
                    ("Сметана", 3),
                ],
            ),
            (
                "Утренние сырники на сковороде",
                "Творожные сырники",
                today + timedelta(days=2),
                4,
                20,
                Recipe.Status.ACTIVE,
                "1. Протереть творог с яйцом и мукой.\n"
                "2. Обжарить с двух сторон до румяной корочки.",
                [
                    ("Творог 9%", 400),
                    ("Куриное яйцо", 2),
                    ("Пшеничная мука", 60),
                ],
            ),
            (
                "Плов на семейный ужин",
                "Куриный плов по-домашнему",
                today + timedelta(days=3),
                5,
                50,
                Recipe.Status.ACTIVE,
                "1. Обжарить куриное филе.\n2. Засыпать промытый рис и томить под крышкой.",
                [("Куриное филе", 500), ("Рис круглозёрный", 350)],
            ),
            (
                "Праздничная шарлотка с корицей",
                "Яблочная шарлотка",
                today + timedelta(days=4),
                6,
                45,
                Recipe.Status.ACTIVE,
                "1. Взбить яйца.\n2. Смешать с мукой и яблоками.\n3. Выпекать 35 минут при 180°C.",
                [("Яблоки", 500), ("Куриное яйцо", 4), ("Пшеничная мука", 180)],
            ),
            (
                "Кружевные блины к завтраку",
                "Тонкие блины на молоке",
                today + timedelta(days=5),
                4,
                25,
                Recipe.Status.ACTIVE,
                "1. Замесить жидкое тесто на тёплом молоке.\n2. Выпекать тонкие блины.",
                [("Молоко", 500), ("Куриное яйцо", 2), ("Пшеничная мука", 220)],
            ),
            (
                "Салат к обеду за 15 минут",
                "Овощной салат по-деревенски",
                today + timedelta(days=6),
                4,
                15,
                Recipe.Status.ACTIVE,
                "1. Нашинковать капусту и овощи.\n2. Заправить и подать к столу.",
                [("Капуста белокочанная", 350), ("Сметана", 2)],
            ),
            (
                "Витаминный компот для детей",
                "Домашний ягодный компот",
                today + timedelta(days=7),
                6,
                20,
                Recipe.Status.ACTIVE,
                "1. Нарезать яблоки.\n2. Довести до кипения и настоять 30 минут.",
                [("Яблоки", 400)],
            ),
            (
                "Прошлогодний архивный рецепт борща",
                "Домашний борщ",
                today + timedelta(days=1),
                4,
                70,
                Recipe.Status.ARCHIVED,
                "Архивная версия рецепта (не блокирует дату в меню).",
                [("Свёкла", 250)],
            ),
        ]

        for (
            title,
            dish_title,
            p_date,
            serv,
            c_time,
            st,
            instr,
            ing_items,
        ) in anna_recipes:
            rec, _ = Recipe.objects.get_or_create(
                title=title,
                author=user_anna,
                defaults={
                    "dish": dish_map[dish_title],
                    "planned_date": p_date,
                    "servings": serv,
                    "cooking_time": c_time,
                    "status": st,
                    "instructions": instr,
                },
            )
            for i_name, amount in ing_items:
                RecipeIngredient.objects.get_or_create(
                    recipe=rec,
                    ingredient=ing_map[i_name],
                    defaults={"amount": amount},
                )

        # Рецепты Бориса (для демонстрации защиты 404 от чужого пользователя)
        boris_rec, _ = Recipe.objects.get_or_create(
            title="Быстрые сырники Бориса",
            author=user_boris,
            defaults={
                "dish": dish_map["Творожные сырники"],
                "planned_date": today + timedelta(days=8),
                "servings": 2,
                "cooking_time": 18,
                "status": Recipe.Status.ACTIVE,
                "instructions": "Личный рецепт Бориса Петрова.",
            },
        )
        RecipeIngredient.objects.get_or_create(
            recipe=boris_rec,
            ingredient=ing_map["Творог 9%"],
            defaults={"amount": 250},
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Демо-данные успешно созданы! Аккаунты: "
                "admin / AdminPass123!, anna / FamilyPass123! (менеджер), boris / FamilyPass123!"
            )
        )
