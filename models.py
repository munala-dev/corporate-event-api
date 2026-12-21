"""SQLAlchemy database models."""

from datetime import date, datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from db import Base


class Event(Base):
    """A company event that employees can register for."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    event_date: Mapped[date]
    location: Mapped[str] = mapped_column(String(200))
    max_capacity: Mapped[int]


class Registration(Base):
    """One employee's registration for one event."""

    __tablename__ = "registrations"
    # The database itself blocks the same email registering twice for an event.
    __table_args__ = (UniqueConstraint("event_id", "employee_email"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    # Deleting an event also deletes its registrations.
    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE")
    )
    employee_name: Mapped[str] = mapped_column(String(100))
    employee_email: Mapped[str] = mapped_column(String(255))
    registered_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )