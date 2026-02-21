from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import relationship
from app.core.database import Base

# Связующая таблица для рецептов и ингредиентов
recipe_ingredients = Table(
    "recipe_ingredients",
    Base.metadata,
    Column("recipe_id", Integer, ForeignKey("recipes.id", ondelete="CASCADE")),
    Column("ingredient_id", Integer, ForeignKey("ingredients.id", ondelete="CASCADE"))
)


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    instructions = Column(String, nullable=False)
    cooking_time = Column(Integer)  # время в минутах
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))

    # Исправляем relationship
    author = relationship("User", back_populates="recipes")
    ingredients = relationship(
        "Ingredient",
        secondary=recipe_ingredients,
        back_populates="recipes"
    )