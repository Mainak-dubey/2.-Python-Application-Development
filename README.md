# Student Management REST API

A beginner-friendly REST API for managing student records, built for the **Codomax Digital Solutions Python Programming Internship — Module 05: Advanced Python Application Development**.

## Features

- FastAPI routes with automatic Swagger UI and OpenAPI documentation.
- SQLAlchemy 2.x ORM with SQLite persistence.
- Pydantic validation for student data.
- API key protection for every student CRUD endpoint.
- CRUD tests backed by a separate in-memory SQLite database.

## Requirements

- Python 3.10 or newer.
- pip and venv.

## Installation and Configuration

Clone the repository:

```bash
git clone https://github.com/Mainak-dubey/2.-Python-Application-Development.git
cd 2.-Python-Application-Development
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and replace the placeholder with a private API key.

The application reads `API_KEY` and `DATABASE_URL` from `.env`. The default database URL creates `students.db` in the project directory.

**Security:** `.env` and local database files are excluded from Git.

## Run the API

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Authentication

Send the configured API key in the `X-API-Key` header for all `/students/` requests.

The welcome and health endpoints are public.

If `API_KEY` is missing, student requests return `503` to indicate that authentication is not configured.

## API Endpoints

| Method | Endpoint | Description | Success |
|---|---|---|---|
| GET | `/` | API welcome message | 200 |
| GET | `/health` | Process health check | 200 |
| POST | `/students/` | Create a student | 201 |
| GET | `/students/` | List all students | 200 |
| GET | `/students/{student_id}` | Retrieve a student | 200 |
| PUT | `/students/{student_id}` | Update a student | 200 |
| DELETE | `/students/{student_id}` | Delete a student | 204 |

## Student Data Validation

| Field | Validation |
|---|---|
| name | 1–100 nonblank characters |
| email | Valid, unique email address |
| age | Integer between 1 and 120 |
| department | 1–100 nonblank characters |
| marks | Number between 0 and 100 |

### HTTP Status Codes

- `200` — Successful request.
- `201` — Student successfully created.
- `204` — Student successfully deleted.
- `401` — Missing or incorrect API key.
- `404` — Student not found.
- `409` — Duplicate email address.
- `422` — Invalid request data.
- `503` — Authentication not configured.

## Example API Requests

Set a shell variable to the same API key configured in `.env`:

```bash
API_KEY_VALUE='replace-with-your-configured-key'
```

### 1. Create a Student

```bash
curl -X POST http://127.0.0.1:8000/students/ \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY_VALUE" \
  -d '{
    "name": "Asha Rao",
    "email": "asha.rao@example.com",
    "age": 20,
    "department": "Computer Science",
    "marks": 91.5
  }'
```

### 2. Retrieve All Students

```bash
curl http://127.0.0.1:8000/students/ \
  -H "X-API-Key: $API_KEY_VALUE"
```

### 3. Retrieve a Student by ID

```bash
curl http://127.0.0.1:8000/students/1 \
  -H "X-API-Key: $API_KEY_VALUE"
```

### 4. Update Student Details

```bash
curl -X PUT http://127.0.0.1:8000/students/1 \
  -H "Content-Type: application/json" \
  -H "X-API-Key: $API_KEY_VALUE" \
  -d '{
    "name": "Asha Rao",
    "email": "asha.rao@example.com",
    "age": 21,
    "department": "Computer Science",
    "marks": 94
  }'
```

### 5. Delete a Student

```bash
curl -X DELETE http://127.0.0.1:8000/students/1 \
  -H "X-API-Key: $API_KEY_VALUE"
```

Replace the example student ID with an existing ID returned by the API.

## Running Tests

Run:

```bash
pytest
```

The tests use HTTPX through FastAPI's `TestClient` and an isolated in-memory SQLite database.

They cover CRUD operations, validation errors, missing authentication, duplicate emails, and nonexistent student IDs. They do not write to the production `students.db` file.

## Project Structure

```text
Python-Application-Development/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   └── routers/
│       ├── __init__.py
│       └── students.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_students.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Module Guide

- `app/main.py` — Creates the FastAPI application and exposes public welcome and health routes.
- `app/database.py` — Configures the SQLAlchemy engine, declarative base, session factory, and request-scoped session dependency.
- `app/config.py` — Loads local `.env` values while preserving environment variables already set by the shell.
- `app/models.py` — Defines the SQLAlchemy Student table.
- `app/schemas.py` — Validates incoming student data and defines response schemas.
- `app/auth.py` — Validates the `X-API-Key` request header.
- `app/routers/students.py` — Implements authenticated student CRUD operations.
- `tests/` — Contains fixtures and endpoint tests using a separate test database.

## Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- HTTPX
- Pytest
- Uvicorn

---

**Developed as part of the Codomax Digital Solutions Python Programming Internship — Module 05.**
