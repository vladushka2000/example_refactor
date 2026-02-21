from fastapi.testclient import TestClient


def test_get_recipes(client: TestClient, test_recipe):
    response = client.get("/api/v1/recipes/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


def test_get_recipe_by_id(client: TestClient, test_recipe):
    response = client.get(f"/api/v1/recipes/{test_recipe.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == test_recipe.name
    assert len(data["ingredients"]) == 2


def test_get_recipe_not_found(client: TestClient):
    response = client.get("/api/v1/recipes/99999")
    assert response.status_code == 404


def test_create_recipe(client: TestClient, test_ingredients, user_token):
    response = client.post(
        "/api/v1/recipes/",
        json={
            "name": "Новый рецепт",
            "instructions": "Инструкция по приготовлению",
            "cooking_time": 45,
            "ingredient_ids": [test_ingredients[0].id, test_ingredients[1].id]
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Новый рецепт"
    assert len(data["ingredients"]) == 2


def test_create_recipe_without_auth(client: TestClient, test_ingredients):
    response = client.post(
        "/api/v1/recipes/",
        json={
            "name": "Новый рецепт",
            "instructions": "Инструкция",
            "cooking_time": 45,
            "ingredient_ids": [1, 2]
        }
    )
    assert response.status_code == 401


def test_update_recipe(client: TestClient, test_recipe, user_token):
    response = client.put(
        f"/api/v1/recipes/{test_recipe.id}",
        json={
            "name": "Обновленный рецепт",
            "instructions": "Новая инструкция"
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Обновленный рецепт"
    assert data["instructions"] == "Новая инструкция"


def test_update_recipe_unauthorized(client: TestClient, test_recipe, db):
    # Создаем другого пользователя
    from app.models.user import User
    from app.core.security import get_password_hash

    other_user = User(
        username="otheruser",
        email="other@example.com",
        hashed_password=get_password_hash("password123")
    )
    db.add(other_user)
    db.commit()

    # Получаем токен для другого пользователя
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "otheruser", "password": "password123"}
    )
    other_token = response.json()["access_token"]

    # Пытаемся обновить рецепт
    response = client.put(
        f"/api/v1/recipes/{test_recipe.id}",
        json={"name": "Чужое обновление"},
        headers={"Authorization": f"Bearer {other_token}"}
    )
    assert response.status_code == 403


def test_delete_recipe(client: TestClient, test_recipe, user_token):
    response = client.delete(
        f"/api/v1/recipes/{test_recipe.id}",
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert response.status_code == 204


def test_search_recipes_by_ingredients(client: TestClient, test_recipe, test_ingredients):
    # Поиск по одному ингредиенту
    response = client.post(
        "/api/v1/recipes/search",
        json={
            "ingredient_ids": [test_ingredients[0].id],
            "match_all": False
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1

    # Поиск по всем ингредиентам
    response = client.post(
        "/api/v1/recipes/search",
        json={
            "ingredient_ids": [test_ingredients[0].id, test_ingredients[1].id],
            "match_all": True
        }
    )
    assert response.status_code == 200

    # Поиск по несуществующим ингредиентам
    response = client.post(
        "/api/v1/recipes/search",
        json={
            "ingredient_ids": [99999],
            "match_all": False
        }
    )
    assert response.status_code == 200
    assert len(response.json()) == 0