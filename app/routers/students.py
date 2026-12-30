"""Authenticated CRUD endpoints for student records."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import require_api_key
from app.database import get_db
from app.models import Student
from app.schemas import StudentCreate, StudentRead, StudentUpdate

router = APIRouter(
    prefix="/students",
    tags=["students"],
    dependencies=[Depends(require_api_key)],
)


def find_student(db: Session, student_id: int) -> Student:
    """Return a student or raise a consistent 404 response."""
    student = db.get(Student, student_id)
    if student is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return student


@router.post("/", response_model=StudentRead, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)) -> Student:
    """Create and return a student record."""
    student = Student(**payload.model_dump())
    db.add(student)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A student with this email already exists") from exc
    db.refresh(student)
    return student


@router.get("/", response_model=list[StudentRead])
def list_students(db: Session = Depends(get_db)) -> list[Student]:
    """Return all students ordered by ID."""
    return list(db.scalars(select(Student).order_by(Student.id)).all())


@router.get("/{student_id}", response_model=StudentRead)
def get_student(student_id: int, db: Session = Depends(get_db)) -> Student:
    """Return one student by ID."""
    return find_student(db, student_id)


@router.put("/{student_id}", response_model=StudentRead)
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)) -> Student:
    """Replace all editable fields for one student."""
    student = find_student(db, student_id)
    for field, value in payload.model_dump().items():
        setattr(student, field, value)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A student with this email already exists") from exc
    db.refresh(student)
    return student


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)) -> Response:
    """Delete one student and return an empty 204 response."""
    student = find_student(db, student_id)
    db.delete(student)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
