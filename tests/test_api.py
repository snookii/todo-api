from fastapi.testclient import TestClient
from app.main import app


def test_bez_tokena_nie_mozna_pobrac_zadan():
    with TestClient(app) as client:
        odp = client.get("/todos")
        assert odp.status_code == 401
