"""Tests for student CRUD and authentication behavior."""

from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db
from app.main import app


def test_welcome_and_health_are_public(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json() == {"status": "healthy"}


def test_create_list_get_update_delete_student(client, auth_headers, student_payload):
    created = client.post("/students/", json=student_payload, headers=auth_headers)
    assert created.status_code == 201
    student = created.json()
    assert student["name"] == student_payload["name"]
    student_id = student["id"]

    listed = client.get("/students/", headers=auth_headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    fetched = client.get(f"/students/{student_id}", headers=auth_headers)
    assert fetched.status_code == 200
    assert fetched.json()["email"] == student_payload["email"]

    updated_payload = {**student_payload, "name": "Asha Kumar", "marks": 95}
    updated = client.put(f"/students/{student_id}", json=updated_payload, headers=auth_headers)
    assert updated.status_code == 200
    assert updated.json()["name"] == "Asha Kumar"

    deleted = client.delete(f"/students/{student_id}", headers=auth_headers)
    assert deleted.status_code == 204
    assert client.get(f"/students/{student_id}", headers=auth_headers).status_code == 404


def test_invalid_student_input_is_rejected(client, auth_headers, student_payload):
    invalid = {**student_payload, "age": 0, "email": "not-an-email", "marks": 105}
    response = client.post("/students/", json=invalid, headers=auth_headers)
    assert response.status_code == 422


def test_missing_authentication_is_rejected(client, student_payload):
    assert client.get("/students/").status_code == 401
    assert client.post("/students/", json=student_payload).status_code == 401


def test_incorrect_authentication_is_rejected(client):
    response = client.get("/students/", headers={"X-API-Key": "incorrect-key"})
    assert response.status_code == 401


def test_nonexistent_student_ids_return_404(client, auth_headers, student_payload):
    assert client.get("/students/999", headers=auth_headers).status_code == 404
    assert client.put("/students/999", json=student_payload, headers=auth_headers).status_code == 404
    assert client.delete("/students/999", headers=auth_headers).status_code == 404


def test_duplicate_email_returns_conflict(client, auth_headers, student_payload):
    assert client.post("/students/", json=student_payload, headers=auth_headers).status_code == 201
    duplicate = {**student_payload, "name": "Another Student"}
    assert client.post("/students/", json=duplicate, headers=auth_headers).status_code == 409


def test_search_department_marks_and_pagination(client, auth_headers, student_payload):
    records = [
        student_payload,
        {**student_payload, "name": "Ben Shah", "email": "ben@example.com", "department": "Physics", "marks": 70},
        {**student_payload, "name": "Cara Sen", "email": "cara@example.com", "marks": 82},
    ]
    for record in records:
        assert client.post("/students/", json=record, headers=auth_headers).status_code == 201
    assert len(client.get("/students/?search=asha", headers=auth_headers).json()) == 1
    assert len(client.get("/students/?department=physics", headers=auth_headers).json()) == 1
    assert len(client.get("/students/?min_marks=80&max_marks=92", headers=auth_headers).json()) == 2
    assert len(client.get("/students/?limit=1&offset=1", headers=auth_headers).json()) == 1
    assert client.get("/students/?limit=0", headers=auth_headers).status_code == 422
    assert client.get("/students/?min_marks=90&max_marks=20", headers=auth_headers).status_code == 422


def test_statistics_reflect_database_records(client, auth_headers, student_payload):
    client.post("/students/", json=student_payload, headers=auth_headers)
    second = {**student_payload, "name": "Ben Shah", "email": "ben@example.com", "department": "Physics", "marks": 80}
    client.post("/students/", json=second, headers=auth_headers)
    response = client.get("/students/statistics", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == {
        "total_students": 2,
        "department_counts": {"Computer Science": 1, "Physics": 1},
        "average_marks": 85.75,
    }


def test_invalid_email_and_blank_text_are_rejected(client, auth_headers, student_payload):
    for changes in ({"email": "not-an-email"}, {"name": "   "}, {"department": " "}):
        response = client.post("/students/", json={**student_payload, **changes}, headers=auth_headers)
        assert response.status_code == 422
        assert response.json()["error"] == "Validation failed"


def test_statistics_requires_authentication(client):
    assert client.get("/students/statistics").status_code == 401


def test_openapi_documents_student_routes(client):
    schema = client.get("/openapi.json").json()
    assert schema["info"]["title"] == "Student Management REST API"
    assert "/students/statistics" in schema["paths"]
    assert schema["components"]["securitySchemes"]["APIKeyHeader"]["name"] == "X-API-Key"


def test_database_error_returns_safe_response(client, auth_headers, monkeypatch):
    class BrokenSession:
        def scalar(self, statement):
            raise SQLAlchemyError("internal database detail")

    def broken_db():
        yield BrokenSession()

    monkeypatch.setitem(app.dependency_overrides, get_db, broken_db)
    response = client.get("/students/statistics", headers=auth_headers)
    assert response.status_code == 500
    assert response.json() == {"detail": "Database operation failed"}
    assert "internal database detail" not in response.text
