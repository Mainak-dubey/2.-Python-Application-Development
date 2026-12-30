"""Tests for student CRUD and authentication behavior."""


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
