from fastapi.testclient import TestClient

def test_get_ingredients(client: TestClient, test_ingredients):
    response = client.get("/api/v1/ingredients/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3

def test_get_ingredient_by_id(client: TestClient, test_ingredients):
    ingredient_id = test_ingredients[0].id
    response = client.get(f"/api/v1/ingredients/{ingredient_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Помидоры"

def test_get_ingredient_not_found(client: TestClient):
    response = client.get("/api/v1/ingredients/99999")
    assert response.status_code == 404

def test_search_ingredients(client: TestClient, test_ingredients):
    response = client.get("/api/v1/ingredients/?search=помидор")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Помидоры"

def test_create_ingredient(client: TestClient):
    response = client.post(
        "/api/v1/ingredients/",
        json={"name": "Новый ингредиент"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Новый ингредиент"
    assert "id" in data

def test_create_duplicate_ingredient(client: TestClient, test_ingredients):
    response = client.post(
        "/api/v1/ingredients/",
        json={"name": "Помидоры"}
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]

def test_update_ingredient(client: TestClient, test_ingredients):
    ingredient_id = test_ingredients[0].id
    response = client.put(
        f"/api/v1/ingredients/{ingredient_id}",
        json={"name": "Обновленный помидор"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Обновленный помидор"

def test_delete_ingredient(client: TestClient, test_ingredients):
    ingredient_id = test_ingredients[0].id
    response = client.delete(f"/api/v1/ingredients/{ingredient_id}")
    assert response.status_code == 204