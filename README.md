# Student Management REST API

A beginner readable REST API for managing student records, built for the Codomax Digital Solutions Python Programming Internship — Module 05: Advanced Python Application Development.

## Features

- FastAPI routes with automatic Swagger UI and OpenAPI documentation
- SQLAlchemy 2.x ORM with SQLite persistence
- Pydantic validation for student data
- API key protection for every student CRUD endpoint
- CRUD tests backed by a separate in-memory SQLite database

## Requirements

Python 3.10 or newer is recommended. These commands work on macOS and other platforms with Python and `venv` installed.

## Installation and configuration

From the project directory, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your local environment file and replace its placeholder with a private API key:

```bash
cp .env.example .env
```

The app reads `API_KEY` and `DATABASE_URL` from `.env`. The default database URL creates `students.db` in the project directory. Neither `.env` nor database files are tracked by Git.

## Run the API

```bash
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Swagger UI is at `http://127.0.0.1:8000/docs`, and ReDoc is at `http://127.0.0.1:8000/redoc`.

## Authentication

Send the configured API key in the `X-API-Key` header for all `/students/` requests. The welcome and health endpoints are public. If `API_KEY` is missing, student requests return `503` to indicate that authentication is not configured.

## Endpoints

| Method | Path | Description | Success |
| --- | --- | --- | --- |
| GET | `/` | API welcome message | 200 |
| GET | `/health` | Process health check | 200 |
| POST | `/students/` | Create a student | 201 |
| GET | `/students/` | List all students | 200 |
| GET | `/students/{student_id}` | Retrieve one student | 200 |
| PUT | `/students/{student_id}` | Replace all student fields | 200 |
| DELETE | `/students/{student_id}` | Delete a student | 204 |

Student fields are `name` (1–100 nonblank characters), `email` (valid unique email address), `age` (1–120), `department` (1–100 nonblank characters), and `marks` (0–100). Invalid request bodies return `422`; missing or incorrect API keys return `401`; missing student IDs return `404`; duplicate email addresses return `409`.

## Example requests

Set a shell variable to the same value as `API_KEY` in your `.env`, then create a record:

```bash
API_KEY_VALUE='replace-with-your-configured-key'
curl -X POST http://127.0.0.1:8000/students/ \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY_VALUE" \
  -d '{"name":"Asha Rao","email":"asha.rao@example.com","age":20,"department":"Computer Science","marks":91.5}'
```

List records and fetch one:

```bash
curl http://127.0.0.1:8000/students/ -H "X-API-Key: $API_KEY_VALUE"
curl http://127.0.0.1:8000/students/1 -H "X-API-Key: $API_KEY_VALUE"
```

Update and delete:

```bash
curl -X PUT http://127.0.0.1:8000/students/1 \
  -H "Content-Type: application/json" -H "X-API-Key: $API_KEY_VALUE" \
  -d '{"name":"Asha Rao","email":"asha.rao@example.com","age":21,"department":"Computer Science","marks":94}'
curl -X DELETE http://127.0.0.1:8000/students/1 -H "X-API-Key: $API_KEY_VALUE"
```

## Tests

```bash
pytest
```

Tests use HTTPX through FastAPI's `TestClient` and an isolated in-memory SQLite database. They cover CRUD behavior, validation errors, missing authentication, duplicate emails, and nonexistent IDs. They do not write to `students.db`.

## Module guide

- `app/main.py` creates the FastAPI app, initializes database tables, and exposes public welcome and health routes.
- `app/database.py` configures the SQLAlchemy engine, declarative base, session factory, and request-scoped session dependency.
- `app/config.py` loads simple local `.env` values while preserving environment variables already set by the shell.
- `app/models.py` defines the SQLAlchemy `Student` table and its persisted columns.
- `app/schemas.py` validates incoming student data and shapes response data.
- `app/auth.py` checks the `X-API-Key` header against the `API_KEY` environment variable.
- `app/routers/students.py` implements authenticated student create, list, retrieve, update, and delete operations.
- `tests/` contains fixtures and endpoint tests, including the separate test database override.
