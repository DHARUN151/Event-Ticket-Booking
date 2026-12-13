"""Event CRUD, search and seat management."""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import utcnow
from app.errors import Conflict, NotFound, ValidationFailed
from app.models import Booking, BookingStatus, Event
from app.schemas import EventCreate, EventUpdate


@dataclass
class EventFilters:
    name: Optional[str] = None
    venue: Optional[str] = None
    category: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    include_past: bool = False


def normalise_code(code: str) -> str:
    return code.strip().upper()


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFound("Event not found")
    return event


def _ensure_code_free(db: Session, code: str, exclude_id: int | None = None) -> None:
    query = select(Event.id).where(Event.code == code)
    if exclude_id is not None:
        query = query.where(Event.id != exclude_id)
    if db.scalar(query) is not None:
        raise Conflict(f"Event code '{code}' already exists")


def create_event(db: Session, data: EventCreate) -> Event:
    code = normalise_code(data.code)
    _ensure_code_free(db, code)
    event = Event(
        code=code,
        name=data.name,
        venue=data.venue,
        category=data.category.value,
        starts_at=data.starts_at,
        price=data.price,
        seats_available=data.seats_available,
    )
    db.add(event)
    try:
        db.commit()
    except IntegrityError:  # lost a race with a concurrent insert
        db.rollback()
        raise Conflict(f"Event code '{code}' already exists")
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event(db, event_id)
    # Read attributes directly: model_dump would run the output serializer (datetime -> str).
    changes = {
        field: getattr(data, field)
        for field in data.model_fields_set
        if getattr(data, field) is not None
    }
    if "code" in changes:
        changes["code"] = normalise_code(changes["code"])
        _ensure_code_free(db, changes["code"], exclude_id=event.id)
    if "category" in changes:
        changes["category"] = changes["category"].value
    for field, value in changes.items():
        setattr(event, field, value)
    db.commit()
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event(db, event_id)
    active = db.scalar(
        select(func.count(Booking.id)).where(
            Booking.event_id == event.id, Booking.status == BookingStatus.CONFIRMED.value
        )
    )
    if active:
        raise Conflict("Event has confirmed bookings and cannot be deleted")
    db.query(Booking).filter(Booking.event_id == event.id).delete()  # cancelled history
    db.delete(event)
    db.commit()


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    event = get_event(db, event_id)
    # Atomic increment so concurrent admin/booking actions never overwrite each other.
    db.execute(
        update(Event).where(Event.id == event.id).values(seats_available=Event.seats_available + seats)
    )
    db.commit()
    db.refresh(event)
    return event


def list_events(db: Session, f: EventFilters | None = None) -> list[Event]:
    f = f or EventFilters()
    if f.min_price is not None and f.max_price is not None and f.min_price > f.max_price:
        raise ValidationFailed("min_price cannot be greater than max_price")
    if f.date_from and f.date_to and f.date_from > f.date_to:
        raise ValidationFailed("date_from cannot be after date_to")

    query = select(Event)
    if not f.include_past:
        query = query.where(Event.starts_at > utcnow())
    if f.name:
        query = query.where(Event.name.ilike(f"%{f.name.strip()}%"))
    if f.venue:
        query = query.where(Event.venue.ilike(f"%{f.venue.strip()}%"))
    if f.category:
        query = query.where(Event.category == f.category)
    if f.date_from:
        query = query.where(Event.starts_at >= f.date_from)
    if f.date_to:
        query = query.where(Event.starts_at <= f.date_to)
    if f.min_price is not None:
        query = query.where(Event.price >= f.min_price)
    if f.max_price is not None:
        query = query.where(Event.price <= f.max_price)
    return list(db.scalars(query.order_by(Event.starts_at)))
