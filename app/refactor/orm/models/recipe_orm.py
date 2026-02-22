from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship

from app.refactor.bases.orm.base_alchemy_model import Base

# Связующая таблица для рецептов и ингредиентов
recipe_ingredients = Table(
    "recipe_ingredients",
    Base.metadata,
    Column("recipe_id", Integer, ForeignKey("recipes.id", ondelete="CASCADE")),
    Column("ingredient_id", Integer, ForeignKey("ingredients.id", ondelete="CASCADE"))
)


class RecipeORM(Base):
    """
    ORM-модель рецепта
    """

    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True, comment="Идентификатор рецепта")
    name = Column(String, index=True, nullable=False, comment="Название рецепта")
    instructions = Column(String, nullable=False, comment="Инструкции")
    cooking_time = Column(Integer, comment="Время готовки, мин")
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), comment="Идентификатор автора")

    author = relationship("UserORM", back_populates="recipes")
    ingredients = relationship(
        "IngredientORM",
        secondary=recipe_ingredients,
        back_populates="recipes"
    )