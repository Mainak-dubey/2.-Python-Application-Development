"""FastAPI application entry point."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import Base, engine, get_db
from app import models  # Import models so create_all can register their tables.
from app.routers.students import router as students_router
from app.logging_config import configure_logging

configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Create production tables at startup unless tests override the DB session."""
    if get_db not in application.dependency_overrides:
        Base.metadata.create_all(bind=engine)
    logger.info("Student Management API started")
    yield
    logger.info("Student Management API stopped")


app = FastAPI(
    title="Student Management REST API",
    description=(
        "A portfolio-ready API for student records, search, filtering, pagination, "
        "and database-backed dashboard statistics. Student routes require the X-API-Key header."
    ),
    version="2.0.0",
    lifespan=lifespan,
)
app.include_router(students_router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Return a stable validation error shape without echoing submitted values."""
    errors = [
        {"location": error.get("loc", []), "message": error.get("msg", "Invalid value")}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"error": "Validation failed", "details": errors})


@app.exception_handler(Exception)
async def unexpected_error_handler(_: Request, exc: Exception) -> JSONResponse:
    """Log unexpected failures and return a generic response to clients."""
    logger.exception("Unexpected application error", exc_info=exc)
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


@app.get("/", tags=["general"])
def welcome() -> dict[str, str]:
    """Return a short API welcome message."""
    return {"message": "Welcome to the Student Management REST API"}


@app.get("/health", tags=["general"])
def health_check() -> dict[str, str]:
    """Report that the API process is running."""
    return {"status": "healthy"}
