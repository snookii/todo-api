import pytest

def test_register_returns_201_and_token(client):
    response = client.post("/auth/register", json={"name": "Ola", "email": "ola@test.pl", "password": "haslo123"})
    assert response.status_code == 201
    assert "token" in response.json()

def test_register_twice_with_same_email_returns_409(client):
    first = client.post("/auth/register", json={"name": "Ola", "email": "ola@test.pl", "password": "haslo123"})
    assert first.status_code == 201
    second = client.post("/auth/register", json={"name": "Ola", "email": "ola@test.pl", "password": "haslo123"})
    assert second.status_code == 409

def test_login_with_correct_credentials_returns_200_and_token(client):
    register = client.post("/auth/register", json={"name": "Ola", "email": "ola@test.pl", "password": "haslo123"})
    assert register.status_code == 201
    login = client.post("/auth/login", json={"email": "ola@test.pl", "password": "haslo123"})
    assert login.status_code == 200
    assert "token" in login.json()

def test_login_with_nonexistent_email_returns_401(client):
    response = client.post("/auth/login", json={"email": "ola@test.pl", "password": "haslo123"})
    assert response.status_code == 401

def test_login_with_wrong_password_returns_401(client):
    register = client.post("/auth/register", json={"name": "Ola", "email": "ola@test.pl", "password": "haslo123"})
    assert register.status_code == 201
    login = client.post("/auth/login", json={"email": "ola@test.pl", "password": "maslo123"})
    assert login.status_code == 401
    assert "token" not in login.json()

def test_create_todo_returns_201(client, token):
    response = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "groceries"
    assert data["description"] == "apple"
    assert "id" in data

def test_todo_list_is_empty_at_start(client, token):
    response = client.get("/todos", headers={"Authorization": token})
    assert response.status_code == 200
    data = response.json()
    assert data["data"] == []
    assert data["total"] == 0

def test_created_todos_are_on_the_list(client, token):
    first = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert first.status_code == 201
    second = client.post("/todos", json={"title": "clothes", "description": "t-shirts"}, headers={"Authorization": token})
    assert second.status_code == 201
    list_response = client.get("/todos", headers={"Authorization": token})
    assert list_response.status_code == 200
    data = list_response.json()
    assert data["total"] == 2
    assert len(data["data"]) == 2
    assert data["data"][0]["title"] == "groceries"
    assert data["data"][1]["title"] == "clothes"

def test_user_sees_only_own_todos(client, token):
    register_ania = client.post("/auth/register", json={"name": "Ania", "email": "ania@test.pl", "password": "haslo123"})
    assert register_ania.status_code == 201
    ola_todo = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert ola_todo.status_code == 201
    ania_token = register_ania.json()["token"]
    ania_list = client.get("/todos", headers={"Authorization": ania_token})
    assert ania_list.status_code == 200
    data = ania_list.json()
    assert data["data"] == []
    assert data["total"] == 0

def test_update_todo_returns_200_and_new_data(client, token):
    create_todo = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert create_todo.status_code == 201
    todo_id = create_todo.json()["id"]
    update_todo = client.put(f"/todos/{todo_id}", json={"title": "clothes", "description": "t-shirts"}, headers={"Authorization": token})
    assert update_todo.status_code == 200
    data = update_todo.json()
    assert data["title"] == "clothes"
    assert data["description"] == "t-shirts"

def test_update_nonexistent_todo_returns_404(client, token):
    todo_id = 9
    update_todo = client.put(f"/todos/{todo_id}", json={"title": "clothes", "description": "t-shirts"}, headers={"Authorization": token})
    assert update_todo.status_code == 404

def test_update_other_users_todo_returns_404(client, token):
    register_ania = client.post("/auth/register", json={"name": "Ania", "email": "ania@test.pl", "password": "haslo123"})
    assert register_ania.status_code == 201
    ania_token = register_ania.json()["token"]
    create_ola_todo = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert create_ola_todo.status_code == 201
    ola_todo_id = create_ola_todo.json()["id"]
    ania_update = client.put(f"/todos/{ola_todo_id}", json={"title": "clothes", "description": "t-shirts"}, headers={"Authorization": ania_token})
    assert ania_update.status_code == 404

def test_delete_todo_returns_204(client, token):
    create_ola_todo = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert create_ola_todo.status_code == 201
    todo_id = create_ola_todo.json()["id"]
    delete_todo = client.delete(f"/todos/{todo_id}", headers={"Authorization": token})
    assert delete_todo.status_code == 204
    check_after_delete = client.get("/todos", headers={"Authorization": token})
    assert check_after_delete.status_code == 200
    data = check_after_delete.json()
    assert data["total"] == 0
    assert data["data"] == []

def test_delete_nonexistent_todo_returns_404(client, token):
    todo_id = 1
    delete_todo = client.delete(f"/todos/{todo_id}", headers={"Authorization": token})
    assert delete_todo.status_code == 404

def test_delete_other_users_todo_returns_404(client, token):
    register_ania = client.post("/auth/register", json={"name": "Ania", "email": "ania@test.pl", "password": "haslo123"})
    assert register_ania.status_code == 201
    ania_token = register_ania.json()["token"]
    create_ola_todo = client.post("/todos", json={"title": "groceries", "description": "apple"}, headers={"Authorization": token})
    assert create_ola_todo.status_code == 201
    ola_todo_id = create_ola_todo.json()["id"]
    ania_delete = client.delete(f"/todos/{ola_todo_id}", headers={"Authorization": ania_token})
    assert ania_delete.status_code == 404

@pytest.mark.parametrize("headers", [{}, {"Authorization": "nieprawdziwy-token"}])
def test_access_todos_without_valid_token_returns_401(client, headers):
    response = client.get("/todos", headers=headers)
    assert response.status_code == 401
