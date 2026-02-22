from app.refactor.bases import base_dto


class IngredientBase(base_dto.BaseDTO):
    name: str


class Ingredient(IngredientBase):
    id: int
