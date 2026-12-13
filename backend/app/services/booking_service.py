"""Booking and cancellation rules."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.clock import utcnow
from app.errors import Conflict, Forbidden, NotFound, ValidationFailed
from app.models import Booking, BookingStatus, Event, User
from app.schemas import BookingOut
from app.services.event_service import get_event


def to_out(booking: Booking) -> BookingOut:
    event = booking.event
    can_cancel = booking.status == BookingStatus.CONFIRMED.value and event.starts_at > utcnow()
    return BookingOut(
        id=booking.id,
        event_id=event.id,
        event_name=event.name,
        event_code=event.code,
        venue=event.venue,
        starts_at=event.starts_at,
        tickets=booking.tickets,
        unit_price=booking.unit_price,
        total_price=booking.total_price,
        booked_at=booking.booked_at,
        status=booking.status,
        can_cancel=can_cancel,
    )


def book_tickets(db: Session, user: User, event_id: int, tickets: int) -> Booking:
    event = get_event(db, event_id)
    if event.starts_at <= utcnow():
        raise ValidationFailed("This event has already started and can no longer be booked")
    if event.seats_available == 0:
        raise ValidationFailed("This event is sold out")
    if tickets > event.seats_available:
        raise ValidationFailed(f"Only {event.seats_available} seat(s) available")

    # Conditional UPDATE keeps the decrement atomic: two simultaneous requests can
    # never push seats below zero, even if both passed the check above.
    result = db.execute(
        update(Event)
        .where(Event.id == event.id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount == 0:
        db.rollback()
        raise ValidationFailed("Not enough seats available")

    booking = Booking(
        user_id=user.id,
        event_id=event.id,
        tickets=tickets,
        unit_price=event.price,
        total_price=round(event.price * tickets, 2),
        status=BookingStatus.CONFIRMED.value,
    )
    db.add(booking)
    db.commit()
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    query = (
        select(Booking)
        .options(joinedload(Booking.event))
        .where(Booking.user_id == user.id)
        .order_by(Booking.booked_at.desc(), Booking.id.desc())
    )
    return list(db.scalars(query))


def cancel_booking(db: Session, user: User, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise NotFound("Booking not found")
    if booking.user_id != user.id:
        raise Forbidden("You can only cancel your own bookings")
    if booking.status == BookingStatus.CANCELLED.value:
        raise Conflict("Booking is already cancelled")
    if booking.event.starts_at <= utcnow():
        raise ValidationFailed("Booking cannot be cancelled after the event has started")

    booking.status = BookingStatus.CANCELLED.value
    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()
    return booking
