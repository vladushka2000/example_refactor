from pydantic import BaseModel
from typing import List, Optional
from app.schemas.ingredient import IngredientResponse


class RecipeBase(BaseModel):
    name: str
    instructions: str
    cooking_time: Optional[int] = None


class RecipeCreate(RecipeBase):
    ingredient_ids: List[int]


class RecipeUpdate(BaseModel):
    name: Optional[str] = None
    instructions: Optional[str] = None
    cooking_time: Optional[int] = None
    ingredient_ids: Optional[List[int]] = None


class RecipeResponse(RecipeBase):
    id: int
    author_id: int
    ingredients: List[IngredientResponse] = []

    class Config:
        from_attributes = True


class RecipeSearch(BaseModel):
    ingredient_ids: List[int]
    match_all: bool = False  # True - все ингредиенты, False - хотя бы один