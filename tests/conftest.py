import pytest
from sqlalchemy import create_engine
from fastapi.testclient import TestClient

from app import database, storage
from app.routers import todos
from app.storage import users, tokens
from app.main import app

@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test.db"
    test_engine = create_engine(f"sqlite:///{test_db_path}")

    monkeypatch.setattr(database, "engine", test_engine)
    monkeypatch.setattr(todos.todo_repository, "engine", test_engine)

    users.clear()
    tokens.clear()

    with TestClient(app) as client:
        yield client

@pytest.fixture
def token(client):
    response = client.post("/auth/register", json={"name": "Ola", "email": "ola@test.pl", "password": "haslo123"})
    return response.json()["token"]