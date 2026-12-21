"""Pydantic schemas for request validation and responses."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class EventBase(BaseModel):
    """Fields and validation rules shared by the event schemas."""

    # Remove spaces around text, so a title of only spaces counts as empty.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200, examples=["Python Workshop"])
    description: str = Field(
        min_length=1, examples=["A hands-on introduction to Python."]
    )
    event_date: date = Field(examples=["2026-11-20"])
    location: str = Field(min_length=1, max_length=200, examples=["Room 101"])
    max_capacity: int = Field(gt=0, le=100000, examples=[30])


class EventCreate(EventBase):
    """Data needed to create an event."""


class EventUpdate(EventBase):
    """Data needed to replace an existing event (PUT)."""


class EventResponse(EventBase):
    """An event as returned by the API."""

    # Allow building this schema directly from a database model object.
    model_config = ConfigDict(from_attributes=True)

    id: int