"""Pydantic request and response schemas."""

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StudentBase(BaseModel):
    """Fields shared by student creation, update, and response schemas."""

    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    age: int = Field(ge=1, le=120)
    department: str = Field(min_length=1, max_length=100)
    marks: float = Field(ge=0, le=100)

    @field_validator("name", "department")
    @classmethod
    def strip_text(cls, value: str) -> str:
        """Reject whitespace-only values and normalize surrounding spaces."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        """Check for a practical address shape without a runtime add-on."""
        cleaned = value.strip()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", cleaned):
            raise ValueError("must be a valid email address")
        return cleaned


class StudentCreate(StudentBase):
    """Payload required to create a student."""


class StudentUpdate(StudentBase):
    """Payload required to replace a student's details."""


class StudentRead(StudentBase):
    """Student representation returned by the API."""

    id: int
    model_config = ConfigDict(from_attributes=True)
