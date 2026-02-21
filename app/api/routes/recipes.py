from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.api.dependencies import get_current_active_user
from app.models.recipe import Recipe
from app.models.user import User
from app.models.ingredient import Ingredient
from app.schemas.recipe import RecipeCreate, RecipeResponse, RecipeUpdate, RecipeSearch

router = APIRouter()


@router.get("/", response_model=List[RecipeResponse])
def get_recipes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    recipes = db.query(Recipe).offset(skip).limit(limit).all()
    return recipes


@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe


@router.post("/search", response_model=List[RecipeResponse])
def search_recipes_by_ingredients(
        search_params: RecipeSearch,
        db: Session = Depends(get_db)
):
    """Поиск рецептов по ингредиентам"""
    ingredient_ids = search_params.ingredient_ids

    if not ingredient_ids:
        return db.query(Recipe).limit(50).all()

    # Подзапрос для подсчета совпадающих ингредиентов
    recipes = db.query(Recipe).join(Recipe.ingredients).filter(
        Ingredient.id.in_(ingredient_ids)
    ).group_by(Recipe.id)

    if search_params.match_all:
        # Ищем рецепты, содержащие ВСЕ указанные ингредиенты
        recipes = recipes.having(
            func.count(func.distinct(Ingredient.id)) == len(ingredient_ids)  # Исправлено: используем func напрямую
        )
    else:
        # Ищем рецепты, содержащие ХОТЯ БЫ ОДИН из указанных ингредиентов
        recipes = recipes.having(
            func.count(func.distinct(Ingredient.id)) >= 1  # Исправлено: используем func напрямую
        )

    return recipes.all()


@router.post("/", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(
        recipe_data: RecipeCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    # Проверяем существование ингредиентов
    ingredients = db.query(Ingredient).filter(
        Ingredient.id.in_(recipe_data.ingredient_ids)
    ).all()

    if len(ingredients) != len(recipe_data.ingredient_ids):
        raise HTTPException(status_code=400, detail="Some ingredients not found")

    # Создаем рецепт
    db_recipe = Recipe(
        name=recipe_data.name,
        instructions=recipe_data.instructions,
        cooking_time=recipe_data.cooking_time,
        author_id=current_user.id
    )

    db_recipe.ingredients = ingredients

    db.add(db_recipe)
    db.commit()
    db.refresh(db_recipe)

    return db_recipe


@router.put("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
        recipe_id: int,
        recipe_data: RecipeUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    db_recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not db_recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    # Проверяем права (только автор может редактировать)
    if db_recipe.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    # Обновляем поля
    if recipe_data.name is not None:
        db_recipe.name = recipe_data.name
    if recipe_data.instructions is not None:
        db_recipe.instructions = recipe_data.instructions
    if recipe_data.cooking_time is not None:
        db_recipe.cooking_time = recipe_data.cooking_time

    # Обновляем ингредиенты
    if recipe_data.ingredient_ids is not None:
        ingredients = db.query(Ingredient).filter(
            Ingredient.id.in_(recipe_data.ingredient_ids)
        ).all()
        db_recipe.ingredients = ingredients

    db.commit()
    db.refresh(db_recipe)

    return db_recipe


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
        recipe_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    db_recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not db_recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")

    # Проверяем права (только автор может удалять)
    if db_recipe.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")

    db.delete(db_recipe)
    db.commit()