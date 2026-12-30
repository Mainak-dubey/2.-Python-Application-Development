# Student Management System — Professional REST API

A student records service built with FastAPI for the **Codomax Digital Solutions Python Programming Internship**. It provides authenticated CRUD, searchable and filterable listings, pagination, and live dashboard statistics backed by SQLite.

## Objectives and features

- Demonstrate modular Python API design, typed schemas, persistence, authentication, logging, exception handling, and automated tests.
- Create, retrieve, replace, and delete student records.
- Search names and emails; filter by department and marks; paginate with `limit` and `offset`.
- Calculate student totals, department counts, and average marks from database rows.
- Validate input and enforce unique email addresses.
- Protect student and statistics routes with an API key. Keep welcome, health, and OpenAPI documentation public.

## Technology

Python 3.10+, FastAPI, SQLAlchemy 2.x, SQLite, Pydantic, Uvicorn, Pytest, HTTPX, and Python's built-in logging.

## Architecture and request flow

```text
HTTP client → FastAPI routes → API key dependency → Pydantic validation
           → SQLAlchemy session → SQLite → response schema → HTTP response
```

`main.py` owns application setup and public endpoints. `routers/students.py` implements use cases and query construction. `schemas.py` validates and serializes API data; `models.py` defines persistence. `database.py` owns the engine and request-scoped sessions. `auth.py`, `config.py`, and `logging_config.py` handle the API key, environment settings, and logs.

## Database schema

The `students` table is created at application startup with SQLAlchemy metadata. This project does not use migrations.

| Column | Type | Rules |
|---|---|---|
| `id` | Integer | Primary key, indexed |
| `name` | String(100) | Required, nonblank |
| `email` | String(254) | Required, unique, indexed, validated address shape |
| `age` | Integer | Required, 1–120 |
| `department` | String(100) | Required, nonblank |
| `marks` | Float | Required, 0–100 |

## Project structure

```text
.
├── app/
│   ├── main.py                 # FastAPI app and lifecycle/error handlers
│   ├── auth.py                 # API key dependency
│   ├── config.py               # Local environment loading
│   ├── database.py             # Engine, Base, and session dependency
│   ├── logging_config.py       # Console and rotating file logging
│   ├── models.py               # SQLAlchemy table model
│   ├── schemas.py              # Pydantic request and response schemas
│   └── routers/students.py     # Student and statistics endpoints
├── tests/
│   ├── conftest.py             # In-memory SQLite and reusable fixtures
│   └── test_students.py        # HTTP API tests
├── logs/                       # Runtime output, ignored by Git
├── .env.example
├── .gitignore
├── DEMO_GUIDE.md
├── README.md
└── requirements.txt
```

## Install and configure

Requirements: Python 3.10 or newer, `venv`, and `pip`.

```bash
git clone <your-repository-url>
cd Python-Application-Development
python3 -m venv .venv
source .venv/bin/activate             # macOS/Linux
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env                 # macOS/Linux
```

On Windows, copy `.env.example` to `.env` in Explorer or run `Copy-Item .env.example .env` in PowerShell. Edit `.env` and set a private, long random `API_KEY`. You can generate one with `python -c "import secrets; print(secrets.token_urlsafe(32))"` and paste it locally; do not share or commit it.

```dotenv
API_KEY=replace-with-a-long-random-secret
DATABASE_URL=sqlite:///./students.db
# Optional: DEBUG, INFO, WARNING, ERROR, or CRITICAL
LOG_LEVEL=INFO
```

Exported process variables take precedence over `.env`. The default SQLite file is created in the working directory and is ignored by Git.

## Run the API

```bash
python -m uvicorn app.main:app --reload
```

- Welcome: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Authentication

Send `X-API-Key: <your configured key>` on every `/students` request, including statistics. The key is never returned by an endpoint or written to logs. If no key is configured, protected requests return `503`. The public routes are `/`, `/health`, `/docs`, `/redoc`, and `/openapi.json`.

## Endpoint reference

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | `/` | Welcome | 200 |
| GET | `/health` | Process health | 200 |
| POST | `/students/` | Create student | 201 |
| GET | `/students/` | Search/list students | 200 |
| GET | `/students/statistics` | Dashboard counts and average | 200 |
| GET | `/students/{student_id}` | Retrieve student | 200 |
| PUT | `/students/{student_id}` | Replace student fields | 200 |
| DELETE | `/students/{student_id}` | Delete student | 204 |

Listing query parameters: `search` (name or email substring), `department` (case-insensitive exact match), `min_marks`, `max_marks`, `limit` (1–500, default 100), and `offset` (0 or greater, default 0). Marks bounds must be between 0 and 100 and the minimum cannot exceed the maximum.

### cURL examples

Set a local shell variable to your configured key. Do not put a real key in a script committed to Git.

```bash
API_KEY_VALUE='your-local-api-key'
curl http://127.0.0.1:8000/health
```

Create:

```bash
curl -X POST http://127.0.0.1:8000/students/ \
  -H 'Content-Type: application/json' -H "X-API-Key: $API_KEY_VALUE" \
  -d '{"name":"Asha Rao","email":"asha.rao@example.com","age":20,"department":"Computer Science","marks":91.5}'
```

Search and paginate:

```bash
curl 'http://127.0.0.1:8000/students/?search=asha&department=Computer%20Science&min_marks=80&limit=10&offset=0' \
  -H "X-API-Key: $API_KEY_VALUE"
```

Read, update, delete, and statistics:

```bash
curl http://127.0.0.1:8000/students/1 -H "X-API-Key: $API_KEY_VALUE"
curl -X PUT http://127.0.0.1:8000/students/1 -H 'Content-Type: application/json' \
  -H "X-API-Key: $API_KEY_VALUE" \
  -d '{"name":"Asha Rao","email":"asha.rao@example.com","age":21,"department":"Computer Science","marks":94}'
curl http://127.0.0.1:8000/students/statistics -H "X-API-Key: $API_KEY_VALUE"
curl -X DELETE http://127.0.0.1:8000/students/1 -H "X-API-Key: $API_KEY_VALUE"
```

## Validation and errors

Names and departments are trimmed, required, and limited to 100 characters. Emails must have a practical `local@domain.suffix` shape and be unique. Age is an integer from 1 through 120; marks are numeric from 0 through 100. Invalid request/query data returns `422` with a sanitized validation response.

| Status | Meaning |
|---|---|
| 200 / 201 / 204 | Successful read/update / creation / deletion |
| 401 | Missing or incorrect API key |
| 404 | Student ID not found |
| 409 | Duplicate email |
| 422 | Validation failure |
| 503 | API key not configured |
| 500 | Safe generic database or unexpected server failure |

Database write transactions roll back on failure. Central handlers avoid returning stack traces or database details. Logs use timestamps, levels, and module names, with console output and rotating `logs/student_api.log`; `logs/` is ignored by Git. Authentication logs do not include credential values.

## Tests

Run the complete suite with:

```bash
pytest -q
```

Tests use FastAPI `TestClient` (HTTPX) and a separate in-memory SQLite database. They cover health/welcome, CRUD, validation, duplicate and missing records, authentication, search/filtering, pagination, statistics, OpenAPI security documentation, and safe database error handling. Latest local result: **13 passed, 0 failed, 0 skipped**. Pytest emitted one upstream Starlette deprecation warning about its current HTTPX integration; it did not affect the result.

## Security, limitations, and future work

Keep `.env` private, use a strong API key, and use HTTPS if deployed behind a trusted production server. `.env`, SQLite files, caches, virtual environments, and logs are ignored. There is no rate limiting, user/role system, migration framework, or deployment configuration. Email validation checks a practical address shape, not mailbox ownership. Future work could add Alembic migrations, richer operational health checks, rate limits, and deployment automation.

## Author and internship context

Prepared by **Mainak Dubey** as the Student Management System capstone for the **Codomax Digital Solutions Python Programming Internship**.
