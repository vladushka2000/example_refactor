from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from app.refactor.bases.orm.base_alchemy_model import Base


class IngredientORM(Base):
    """
    ORM-модель ингредиента
    """

    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True, comment="Идентификатор ингредиента")
    name = Column(String, unique=True, index=True, nullable=False, comment="Название ингредиента")

    recipes = relationship(
        "RecipeORM",
        secondary="recipe_ingredients",
        back_populates="ingredients",
        viewonly=True
    )