# Этот файл важен для правильного порядка импорта
from app.models.user import User
from app.models.ingredient import Ingredient
from app.models.recipe import Recipe, recipe_ingredients

# Экспортируем все модели
__all__ = ["User", "Ingredient", "Recipe", "recipe_ingredients"]