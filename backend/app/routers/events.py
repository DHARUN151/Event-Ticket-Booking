from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, require_admin
from app.models import Category, User
from app.schemas import (
    AddSeatsRequest, BookingOut, BookRequest, EventCreate, EventOut, EventUpdate, UtcDateTime,
)
from app.services import booking_service, event_service
from app.services.event_service import EventFilters

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post("", response_model=EventOut, status_code=201)
def create_event(data: EventCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.create_event(db, data)


@router.get("", response_model=list[EventOut])
def list_events(
    include_past: bool = False, db: Session = Depends(get_db), _: User = Depends(get_current_user)
):
    return event_service.list_events(db, EventFilters(include_past=include_past))


# NOTE: must be declared before "/{event_id}" routes so "search" is not parsed as an id.
@router.get("/search", response_model=list[EventOut])
def search_events(
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[Category] = None,
    date_from: Optional[UtcDateTime] = None,
    date_to: Optional[UtcDateTime] = None,
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    include_past: bool = False,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    filters = EventFilters(
        name=name, venue=venue, category=category.value if category else None,
        date_from=date_from, date_to=date_to, min_price=min_price, max_price=max_price,
        include_past=include_past,
    )
    return event_service.list_events(db, filters)


@router.put("/{event_id}", response_model=EventOut)
def update_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.update_event(db, event_id, data)


@router.delete("/{event_id}", status_code=204)
def delete_event(event_id: int, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/add-seats", response_model=EventOut)
def add_seats(event_id: int, data: AddSeatsRequest, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return event_service.add_seats(db, event_id, data.seats)


@router.post("/{event_id}/book", response_model=BookingOut, status_code=201)
def book(event_id: int, data: BookRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    booking = booking_service.book_tickets(db, user, event_id, data.tickets)
    return booking_service.to_out(booking)
