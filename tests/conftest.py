import pytest
import os
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.main import app
from app.core.database import Base, get_db
from app.core.security import get_password_hash
from app.models.user import User
from app.models.ingredient import Ingredient
from app.models.recipe import Recipe

# Используем тестовую PostgreSQL базу данных
# Убедитесь, что PostgreSQL запущен и создана база данных test_recipe_db
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://user:password@localhost:5433/test_recipe_db"
)

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Переопределение зависимости get_db для тестов"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Создает таблицы один раз для всей сессии тестов"""
    # Удаляем все таблицы если они существуют
    Base.metadata.drop_all(bind=engine)
    # Создаем таблицы заново
    Base.metadata.create_all(bind=engine)
    yield
    # Очищаем после всех тестов
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """Фикстура для сессии базы данных"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        # Откатываем все незакоммиченные изменения и закрываем соединение
        db.rollback()
        db.close()


@pytest.fixture(scope="function")
def client() -> Generator:
    """Фикстура для тестового клиента"""
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="function")
def test_user(db: Session) -> User:
    """Создает тестового пользователя"""
    # Очищаем пользователей перед созданием нового
    db.query(User).delete()
    db.commit()

    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=get_password_hash("password123"),
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture(scope="function")
def test_ingredients(db: Session) -> list:
    """Создает тестовые ингредиенты"""
    # Очищаем ингредиенты перед созданием новых
    db.query(Ingredient).delete()
    db.commit()

    ingredients = []
    ingredient_names = ["Помидоры", "Огурцы", "Лук"]

    for name in ingredient_names:
        ingredient = Ingredient(name=name)
        db.add(ingredient)
        ingredients.append(ingredient)

    db.commit()

    # Обновляем объекты, чтобы получить ID
    for ingredient in ingredients:
        db.refresh(ingredient)

    return ingredients


@pytest.fixture(scope="function")
def test_recipe(db: Session, test_user: User, test_ingredients: list) -> Recipe:
    """Создает тестовый рецепт"""
    # Очищаем рецепты перед созданием нового
    db.query(Recipe).delete()
    db.commit()

    recipe = Recipe(
        name="Тестовый рецепт",
        instructions="Тестовая инструкция",
        cooking_time=30,
        author_id=test_user.id
    )
    recipe.ingredients = test_ingredients[:2]
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


@pytest.fixture(scope="function")
def user_token(client: TestClient, test_user: User) -> str:
    """Получает токен для тестового пользователя"""
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "testuser",
            "password": "password123"
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture(scope="function")
def another_user(db: Session) -> User:
    """Создает другого тестового пользователя"""
    # Проверяем, не существует ли уже такой пользователь
    existing = db.query(User).filter(User.username == "anotheruser").first()
    if existing:
        db.delete(existing)
        db.commit()

    user = User(
        username="anotheruser",
        email="another@example.com",
        hashed_password=get_password_hash("password123"),
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture(scope="function")
def another_user_token(client: TestClient, another_user: User) -> str:
    """Получает токен для другого пользователя"""
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "anotheruser",
            "password": "password123"
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]