"""Shared test fixtures using an isolated in-memory SQLite database."""

import os

os.environ["API_KEY"] = "test-api-key"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app import models  # noqa: F401

TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(bind=TEST_ENGINE, autoflush=False, expire_on_commit=False)


def override_get_db():
    """Give each test a fresh session connected only to the test database."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    """Provide an HTTPX-backed client and a clean in-memory database."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture()
def auth_headers():
    """Headers accepted by the test API key dependency."""
    return {"X-API-Key": "test-api-key"}


@pytest.fixture()
def student_payload():
    """Valid sample data used by CRUD tests."""
    return {
        "name": "Asha Rao",
        "email": "asha.rao@example.com",
        "age": 20,
        "department": "Computer Science",
        "marks": 91.5,
    }
