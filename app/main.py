"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app import models  # Import models so create_all can register their tables.
from app.routers.students import router as students_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create database tables when the application starts."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Student Management REST API",
    description="A secure REST API for managing student records.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(students_router)


@app.get("/", tags=["general"])
def welcome() -> dict[str, str]:
    """Return a short API welcome message."""
    return {"message": "Welcome to the Student Management REST API"}


@app.get("/health", tags=["general"])
def health_check() -> dict[str, str]:
    """Report that the API process is running."""
    return {"status": "healthy"}
