import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user import User
from app.models.ingredient import Ingredient
from app.models.recipe import Recipe
from app.core.security import get_password_hash


def seed_database():
    db = SessionLocal()

    try:
        # Проверяем, есть ли уже данные
        if db.query(User).count() > 0:
            print("Database already has data, skipping seed")
            return

        print("Seeding database...")

        # Создаем тестового пользователя
        test_user = User(
            username="testuser",
            email="test@example.com",
            hashed_password=get_password_hash("password123"),
            is_active=True
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)

        print(f"Created user: {test_user.username}")

        # Создаем ингредиенты
        ingredients_data = [
            "Помидоры", "Огурцы", "Лук", "Чеснок", "Картофель",
            "Морковь", "Капуста", "Курица", "Говядина", "Рыба",
            "Яйца", "Молоко", "Масло растительное", "Мука", "Сахар",
            "Соль", "Перец черный", "Рис", "Гречка", "Макароны"
        ]

        ingredients = []
        for name in ingredients_data:
            ingredient = Ingredient(name=name)
            db.add(ingredient)
            ingredients.append(ingredient)

        db.commit()
        print(f"Created {len(ingredients)} ingredients")

        # Обновляем ингредиенты, чтобы получить их ID
        ingredient_dict = {}
        for ingredient in ingredients:
            db.refresh(ingredient)
            ingredient_dict[ingredient.name] = ingredient

        # Создаем рецепты
        recipes_data = [
            {
                "name": "Омлет с помидорами",
                "instructions": "1. Взбейте яйца с молоком и солью\n2. Нарежьте помидоры\n3. Обжарьте помидоры на сковороде\n4. Залейте яичной смесью\n5. Готовьте на среднем огне 5-7 минут",
                "cooking_time": 15,
                "ingredients": ["Яйца", "Молоко", "Помидоры", "Масло растительное", "Соль"]
            },
            {
                "name": "Куриный суп",
                "instructions": "1. Сварите куриный бульон\n2. Добавьте нарезанные овощи\n3. Варите до готовности овощей\n4. Посолите, поперчите по вкусу",
                "cooking_time": 60,
                "ingredients": ["Курица", "Картофель", "Морковь", "Лук", "Соль", "Перец черный"]
            },
            {
                "name": "Гречка с луком",
                "instructions": "1. Отварите гречку\n2. Обжарьте лук на масле\n3. Смешайте с гречкой\n4. Добавьте соль и перец по вкусу",
                "cooking_time": 30,
                "ingredients": ["Гречка", "Лук", "Масло растительное", "Соль", "Перец черный"]
            },
            {
                "name": "Салат овощной",
                "instructions": "1. Нарежьте помидоры, огурцы и лук\n2. Добавьте соль, перец и масло\n3. Перемешайте",
                "cooking_time": 10,
                "ingredients": ["Помидоры", "Огурцы", "Лук", "Масло растительное", "Соль", "Перец черный"]
            },
            {
                "name": "Макароны по-флотски",
                "instructions": "1. Отварите макароны\n2. Обжарьте фарш с луком\n3. Смешайте макароны с фаршем\n4. Подавайте горячим",
                "cooking_time": 40,
                "ingredients": ["Макароны", "Говядина", "Лук", "Масло растительное", "Соль", "Перец черный"]
            }
        ]

        recipes_created = 0
        for recipe_data in recipes_data:
            recipe_ingredients = []
            for ing_name in recipe_data["ingredients"]:
                if ing_name in ingredient_dict:
                    recipe_ingredients.append(ingredient_dict[ing_name])
                else:
                    print(f"Warning: Ingredient '{ing_name}' not found")

            if recipe_ingredients:  # Создаем рецепт только если есть ингредиенты
                recipe = Recipe(
                    name=recipe_data["name"],
                    instructions=recipe_data["instructions"],
                    cooking_time=recipe_data["cooking_time"],
                    author_id=test_user.id
                )
                recipe.ingredients = recipe_ingredients
                db.add(recipe)
                recipes_created += 1

        db.commit()
        print(f"Created {recipes_created} recipes")
        print("Database seeded successfully!")

    except Exception as e:
        print(f"Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()