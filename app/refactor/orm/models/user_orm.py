from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship

from app.refactor.bases.orm.base_alchemy_model import Base


class UserORM(Base):
    """
    ORM-модель пользователя
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, comment="Идентификатор пользователя")
    username = Column(String, unique=True, index=True, nullable=False, comment="Имя пользователя")
    email = Column(String, unique=True, index=True, nullable=False, comment="Email пользователя")
    hashed_password = Column(String, nullable=False, comment="Хешированный пароль")
    is_active = Column(Boolean, default=True, comment="Флаг активности пользователя")

    recipes = relationship("RecipeORM", back_populates="author", cascade="all, delete-orphan")