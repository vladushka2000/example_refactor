from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.ingredient import Ingredient
from app.schemas.ingredient import IngredientCreate, IngredientResponse

router = APIRouter()


@router.get("/", response_model=List[IngredientResponse])
def get_ingredients(
        skip: int = 0,
        limit: int = 100,
        search: str = None,
        db: Session = Depends(get_db)
):
    query = db.query(Ingredient)

    if search:
        query = query.filter(Ingredient.name.ilike(f"%{search}%"))

    ingredients = query.offset(skip).limit(limit).all()
    return ingredients


@router.get("/{ingredient_id}", response_model=IngredientResponse)
def get_ingredient(ingredient_id: int, db: Session = Depends(get_db)):
    ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")
    return ingredient


@router.post("/", response_model=IngredientResponse, status_code=status.HTTP_201_CREATED)
def create_ingredient(
        ingredient_data: IngredientCreate,
        db: Session = Depends(get_db)
):
    # Проверяем уникальность
    existing = db.query(Ingredient).filter(
        Ingredient.name.ilike(ingredient_data.name)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Ingredient already exists")

    db_ingredient = Ingredient(name=ingredient_data.name)
    db.add(db_ingredient)
    db.commit()
    db.refresh(db_ingredient)

    return db_ingredient


@router.put("/{ingredient_id}", response_model=IngredientResponse)
def update_ingredient(
        ingredient_id: int,
        ingredient_data: IngredientCreate,
        db: Session = Depends(get_db)
):
    db_ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not db_ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    # Проверяем уникальность нового имени
    existing = db.query(Ingredient).filter(
        Ingredient.name.ilike(ingredient_data.name),
        Ingredient.id != ingredient_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Ingredient with this name already exists")

    db_ingredient.name = ingredient_data.name
    db.commit()
    db.refresh(db_ingredient)

    return db_ingredient


@router.delete("/{ingredient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ingredient(
        ingredient_id: int,
        db: Session = Depends(get_db)
):
    db_ingredient = db.query(Ingredient).filter(Ingredient.id == ingredient_id).first()
    if not db_ingredient:
        raise HTTPException(status_code=404, detail="Ingredient not found")

    db.delete(db_ingredient)
    db.commit()