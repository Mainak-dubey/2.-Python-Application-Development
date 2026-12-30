# Student Management API — Demo Guide

## Introduction

Present this project as a secure, tested REST API for managing student records. It supports student CRUD, search and filters, pagination, and live dashboard statistics.

## Technology and architecture

The project uses FastAPI and Pydantic for HTTP routes and validation, SQLAlchemy 2.x for database access, SQLite for persistence, and an API key dependency for protected routes. `app/main.py` creates the application; `app/routers/students.py` provides endpoints; `models.py` and `schemas.py` separate database and API shapes; `database.py` manages sessions. Logs go to the console and ignored `logs/` files. Pytest and HTTPX exercise the API against in-memory SQLite.

## Start the server and docs

```bash
source .venv/bin/activate
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` and use Swagger's **Authorize** button to enter the local `X-API-Key` value from `.env`. Do not show the actual key in a recording.

## Suggested live demonstration sequence

1. Show `/health` and the API documentation.
2. Call `POST /students/` with valid sample data; note the `201` and returned record ID.
3. Call `GET /students/` and `GET /students/{student_id}` to show the saved record.
4. Call the list route with `search`, `department`, `min_marks`, and `limit` query parameters.
5. Call `PUT /students/{student_id}` and show the updated response.
6. Call `/students/statistics` and point out that totals and averages reflect records in SQLite.
7. Demonstrate authentication failure by calling a student route without the key; show `401` without entering or displaying any credential.
8. Demonstrate validation by submitting an invalid email or marks above 100; show the safe `422` response.
9. Call `DELETE /students/{student_id}` and show `204`.

For repeatable demo records, use a distinct email each time or delete the record afterward.

## Automated tests

Run `pytest -q` from the project root. The test fixture uses in-memory SQLite and does not touch the normal student database.

## 3–5 minute video script

**0:00–0:30 — Introduction.** “This is my Student Management System capstone for the Codomax Digital Solutions Python Programming Internship. It is a FastAPI REST API with protected student management and dashboard statistics.”

**0:30–1:00 — Stack and structure.** Briefly show the app, router, schemas, model, database, auth, and test modules. Explain that the API validates with Pydantic and persists through SQLAlchemy to SQLite.

**1:00–2:15 — CRUD.** Open Swagger, authorize privately, create a student, list and retrieve it, update its marks, and delete it.

**2:15–3:00 — Features.** Show list search/filter/pagination and statistics calculated from stored rows.

**3:00–3:40 — Error behavior.** Show a missing-key `401` and invalid input `422`, keeping the key itself out of frame.

**3:40–4:30 — Quality.** Run `pytest -q`, show the actual result, and explain the suite uses an isolated in-memory database. Close with the project structure and README.

This guide prepares a recording; no demo video is included or claimed.
