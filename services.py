"""Business logic and database operations."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Event, Registration
from schemas import EventCreate, EventUpdate, RegistrationCreate


class NotFoundError(Exception):
    """Raised when a requested record does not exist."""

class ConflictError(Exception):
    """Raised for a duplicate registration or a full event."""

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

async def create_registration(
    db: AsyncSession, event_id: int, data: RegistrationCreate
) -> Registration:
    """Register an employee for an event, enforcing the business rules."""
    # Lock the event row so two people cannot take the last seat together.
    event = await db.get(Event, event_id, with_for_update=True)
    if event is None:
        raise NotFoundError(f"Event with ID {event_id} was not found.")

    # Lowercase, so Ali@acme.com and ali@acme.com count as the same person.
    email = data.employee_email.lower()

    duplicate = await db.scalar(
        select(Registration).where(
            Registration.event_id == event_id,
            Registration.employee_email == email,
        )
    )
    if duplicate is not None:
        raise ConflictError("This employee is already registered for this event.")

    count = await db.scalar(
        select(func.count(Registration.id)).where(Registration.event_id == event_id)
    )
    if count >= event.max_capacity:
        raise ConflictError("This event is full.")

    registration = Registration(
        event_id=event_id,
        employee_name=data.employee_name,
        employee_email=email,
    )
    db.add(registration)
    await db.commit()
    # Load the registration time that the database filled in.
    await db.refresh(registration)
    return registration


async def get_registrations(db: AsyncSession, event_id: int) -> list[Registration]:
    """Return all registrations for one event."""
    await get_event(db, event_id)  # Gives 404 if the event does not exist.
    result = await db.scalars(
        select(Registration)
        .where(Registration.event_id == event_id)
        .order_by(Registration.id)
    )
    return list(result.all())


async def delete_registration(db: AsyncSession, registration_id: int) -> None:
    """Cancel a registration."""
    registration = await db.get(Registration, registration_id)
    if registration is None:
        raise NotFoundError(f"Registration with ID {registration_id} was not found.")
    await db.delete(registration)
    await db.commit()