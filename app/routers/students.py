"""Authenticated student CRUD, search, filtering, and dashboard routes."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.auth import require_api_key
from app.database import get_db
from app.models import Student
from app.schemas import StudentCreate, StudentRead, StudentUpdate

logger = logging.getLogger(__name__)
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


def commit_or_conflict(db: Session) -> None:
    """Commit an operation, translating integrity and database errors safely."""
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        logger.info("Student write rejected by a database uniqueness constraint")
        raise HTTPException(status_code=409, detail="A student with this email already exists") from exc
    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Database error during student write")
        raise HTTPException(status_code=500, detail="Database operation failed") from exc


@router.post(
    "/", response_model=StudentRead, status_code=status.HTTP_201_CREATED,
    summary="Create a student", responses={409: {"description": "Email already exists"}},
)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)) -> Student:
    """Create a student with a unique email address."""
    student = Student(**payload.model_dump())
    db.add(student)
    commit_or_conflict(db)
    db.refresh(student)
    logger.info("Created student id=%s", student.id)
    return student


@router.get(
    "/", response_model=list[StudentRead], summary="Search and list students",
    description="Supports name/email search, department and marks filters, and limit/offset pagination.",
)
def list_students(
    search: str | None = Query(default=None, min_length=1, max_length=254),
    department: str | None = Query(default=None, min_length=1, max_length=100),
    min_marks: float | None = Query(default=None, ge=0, le=100),
    max_marks: float | None = Query(default=None, ge=0, le=100),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[Student]:
    """Return matching students in stable ID order."""
    if min_marks is not None and max_marks is not None and min_marks > max_marks:
        raise HTTPException(status_code=422, detail="min_marks must not exceed max_marks")
    statement = select(Student)
    if search:
        term = f"%{search.strip()}%"
        statement = statement.where(or_(Student.name.ilike(term), Student.email.ilike(term)))
    if department:
        statement = statement.where(Student.department.ilike(department.strip()))
    if min_marks is not None:
        statement = statement.where(Student.marks >= min_marks)
    if max_marks is not None:
        statement = statement.where(Student.marks <= max_marks)
    statement = statement.order_by(Student.id).offset(offset).limit(limit)
    try:
        return list(db.scalars(statement).all())
    except SQLAlchemyError as exc:
        logger.exception("Database error while listing students")
        raise HTTPException(status_code=500, detail="Database operation failed") from exc


@router.get("/statistics", summary="Get dashboard statistics", tags=["statistics"])
def student_statistics(db: Session = Depends(get_db)) -> dict[str, object]:
    """Calculate totals, department counts, and average marks from stored rows."""
    try:
        total = db.scalar(select(func.count()).select_from(Student)) or 0
        average = db.scalar(select(func.avg(Student.marks)))
        rows = db.execute(
            select(Student.department, func.count(Student.id))
            .group_by(Student.department).order_by(Student.department)
        ).all()
    except SQLAlchemyError as exc:
        logger.exception("Database error while calculating student statistics")
        raise HTTPException(status_code=500, detail="Database operation failed") from exc
    return {
        "total_students": total,
        "department_counts": {department: count for department, count in rows},
        "average_marks": round(average, 2) if average is not None else None,
    }


@router.get("/{student_id}", response_model=StudentRead, summary="Get a student by ID")
def get_student(student_id: int, db: Session = Depends(get_db)) -> Student:
    """Return one student by ID."""
    return find_student(db, student_id)


@router.put("/{student_id}", response_model=StudentRead, summary="Replace student details")
def update_student(student_id: int, payload: StudentUpdate, db: Session = Depends(get_db)) -> Student:
    """Replace all editable fields for one student."""
    student = find_student(db, student_id)
    for field, value in payload.model_dump().items():
        setattr(student, field, value)
    commit_or_conflict(db)
    db.refresh(student)
    logger.info("Updated student id=%s", student.id)
    return student


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a student")
def delete_student(student_id: int, db: Session = Depends(get_db)) -> Response:
    """Delete one student and return an empty 204 response."""
    student = find_student(db, student_id)
    db.delete(student)
    commit_or_conflict(db)
    logger.info("Deleted student id=%s", student_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
