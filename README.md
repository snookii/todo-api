# Todo API

A REST API for managing a personal todo list, built with **FastAPI** and **SQLite**.
Users register, log in to get a token, and then create, list, update and delete their own todos.
Each user can only see and change their own todos.

## Tech stack

- Python, FastAPI
- SQLite + SQLAlchemy
- Pydantic (request validation)
- pytest (automated API tests)

## Features

- Registration and login with token-based authentication
- CRUD operations on todos (create, read, update, delete)
- Pagination of the todo list (`page`, `limit`)
- Input validation (e.g. title length, minimum password length)
- Users are isolated from each other: another user's todo returns `404`

## Project structure

```
app/
  main.py            # app setup: routers, middleware, database init
  database.py        # database connection and schema initialization
  schema.sql         # SQL table definition
  middleware/        # checks the Authorization token for /todos
  routers/           # HTTP endpoints (auth, todos)
  services/          # business logic layer
  repositories/      # database access (SQL / SQLAlchemy)
  models/            # Pydantic request/response models
  persistence/       # SQLAlchemy ORM entity
tests/
  conftest.py        # fixtures: isolated test database per test, test user token
  test_api.py        # API tests
```

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000.
Interactive documentation (Swagger UI) is available at http://127.0.0.1:8000/docs.

## API endpoints

| Method | Path              | Description                        | Auth |
|--------|-------------------|------------------------------------|------|
| POST   | `/auth/register`  | Register a new user, returns token | no   |
| POST   | `/auth/login`     | Log in, returns token              | no   |
| GET    | `/todos`          | List your todos (`?page=1&limit=10`) | yes |
| POST   | `/todos`          | Create a todo                      | yes  |
| PUT    | `/todos/{id}`     | Update a todo                      | yes  |
| DELETE | `/todos/{id}`     | Delete a todo                      | yes  |

Authenticated requests send the token in the `Authorization` header.

Example:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name": "Ola", "email": "ola@example.com", "password": "secret123"}'
# -> {"token": "<your-token>"}

curl -X POST http://127.0.0.1:8000/todos \
  -H "Authorization: <your-token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "groceries", "description": "apples"}'
```

## Running tests

```bash
pytest
```

Each test runs against a fresh, temporary SQLite database, so tests don't affect each other or your local data.

## Known limitations and next steps

This is a learning project. Things I plan to improve:

- Store users and tokens in the database (currently they are kept in memory and reset on server restart)
- Hash passwords instead of storing them in plain text
- Finish moving the repository from raw SQL to the SQLAlchemy ORM
