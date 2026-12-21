"""Application entry point and API endpoints."""

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Path, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

import services
from db import Base, engine, get_db
from schemas import (
    EventCreate,
    EventResponse,
    EventUpdate,
    RegistrationCreate,
    RegistrationResponse,
)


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

# Reusable types, so each endpoint doesn't repeat them.
Database = Annotated[AsyncSession, Depends(get_db)]
EventId = Annotated[int, Path(ge=1, le=2147483647, description="Event ID")]
RegistrationId = Annotated[
    int, Path(ge=1, le=2147483647, description="Registration ID")
]
NOT_FOUND = {404: {"description": "Event not found"}}


@app.exception_handler(services.NotFoundError)
async def not_found_handler(request: Request, error: services.NotFoundError):
    """Turn a NotFoundError into a 404 response."""
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(services.ConflictError)
async def conflict_handler(request: Request, error: services.ConflictError):
    """Turn a ConflictError into a 409 response."""
    return JSONResponse(status_code=409, content={"detail": str(error)})


@app.get("/", tags=["General"], summary="Check that the API is running")
async def root():
    """Return a short status message."""
    return {"message": "Corporate Event Management API is running"}


@app.post(
    "/events",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create an event",
)
async def create_event(data: EventCreate, db: Database):
    """Create a new event."""
    return await services.create_event(db, data)


@app.get(
    "/events",
    response_model=list[EventResponse],
    tags=["Events"],
    summary="List all events",
)
async def get_events(db: Database):
    """Retrieve all events."""
    return await services.get_events(db)


@app.get(
    "/events/{event_id}",
    response_model=EventResponse,
    responses=NOT_FOUND,
    tags=["Events"],
    summary="Get one event",
)
async def get_event(event_id: EventId, db: Database):
    """Retrieve a specific event by its ID."""
    return await services.get_event(db, event_id)


@app.put(
    "/events/{event_id}",
    response_model=EventResponse,
    responses=NOT_FOUND,
    tags=["Events"],
    summary="Update an event",
)
async def update_event(event_id: EventId, data: EventUpdate, db: Database):
    """Replace the details of an existing event."""
    return await services.update_event(db, event_id, data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    tags=["Events"],
    summary="Delete an event",
)
async def delete_event(event_id: EventId, db: Database):
    """Delete an event and its registrations."""
    await services.delete_event(db, event_id)


@app.post(
    "/events/{event_id}/registrations",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    responses={**NOT_FOUND, 409: {"description": "Duplicate or event full"}},
    tags=["Registrations"],
    summary="Register for an event",
)
async def create_registration(
    event_id: EventId, data: RegistrationCreate, db: Database
):
    """Register an employee for an event."""
    return await services.create_registration(db, event_id, data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[RegistrationResponse],
    responses=NOT_FOUND,
    tags=["Registrations"],
    summary="List an event's registrations",
)
async def get_registrations(event_id: EventId, db: Database):
    """Retrieve all registrations for an event."""
    return await services.get_registrations(db, event_id)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"description": "Registration not found"}},
    tags=["Registrations"],
    summary="Cancel a registration",
)
async def delete_registration(registration_id: RegistrationId, db: Database):
    """Cancel a registration."""
    await services.delete_registration(db, registration_id)