"""Application entry point and API endpoints."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

import models  # noqa: F401  (registers the tables on Base)
from db import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create any missing tables when the app starts."""
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Corporate Event Management API",
    description="Manage Acme Corp's events and employee registrations.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["General"], summary="Check that the API is running")
async def root():
    """Return a short status message."""
    return {"message": "Corporate Event Management API is running"}