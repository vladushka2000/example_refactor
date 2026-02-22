from app.refactor.bases import base_web_schema


class IngredientBase(base_web_schema.BaseWebSchema):
    name: str


class Ingredient(IngredientBase):
    id: int
