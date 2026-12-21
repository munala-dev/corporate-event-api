"""Business logic and database operations."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Event
from schemas import EventCreate, EventUpdate


class NotFoundError(Exception):
    """Raised when a requested record does not exist."""


async def create_event(db: AsyncSession, data: EventCreate) -> Event:
    """Save a new event and return it."""
    event = Event(**data.model_dump())
    db.add(event)
    await db.commit()
    return event


async def get_events(db: AsyncSession) -> list[Event]:
    """Return all events, ordered by ID."""
    result = await db.scalars(select(Event).order_by(Event.id))
    return list(result.all())


async def get_event(db: AsyncSession, event_id: int) -> Event:
    """Return one event, or raise NotFoundError."""
    event = await db.get(Event, event_id)
    if event is None:
        raise NotFoundError(f"Event with ID {event_id} was not found.")
    return event


async def update_event(db: AsyncSession, event_id: int, data: EventUpdate) -> Event:
    """Replace all editable fields of an existing event."""
    event = await get_event(db, event_id)
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    await db.commit()
    return event


async def delete_event(db: AsyncSession, event_id: int) -> None:
    """Delete an event."""
    event = await get_event(db, event_id)
    await db.delete(event)
    await db.commit()