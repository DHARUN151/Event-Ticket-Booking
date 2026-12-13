from datetime import timedelta

from app.clock import utcnow
from app.models import Booking, Event


def book(client, headers, event_id, tickets=2):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers).json()


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def seats(client, headers, event_id):
    return next(e for e in client.get("/api/events", headers=headers).json() if e["id"] == event_id)["seats_available"]


def test_cancel_marks_cancelled_and_returns_seats(client, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 3)
    assert seats(client, user_headers, event["id"]) == 7
    res = cancel(client, user_headers, booking["id"])
    assert res.status_code == 200 and res.json()["status"] == "cancelled" and res.json()["can_cancel"] is False
    assert seats(client, user_headers, event["id"]) == 10


def test_cannot_cancel_twice_and_seats_not_returned_twice(client, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 3)
    cancel(client, user_headers, booking["id"])
    res = cancel(client, user_headers, booking["id"])
    assert res.status_code == 409 and "already" in res.json()["detail"]
    assert seats(client, user_headers, event["id"]) == 10


def test_only_owner_can_cancel(client, make_user, user_headers, create_event):
    other = make_user("other@example.com")
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 2)
    assert cancel(client, other, booking["id"]).status_code == 403
    assert seats(client, user_headers, event["id"]) == 8


def test_admin_cannot_cancel_someone_elses_booking(client, admin_headers, user_headers, create_event):
    event = create_event()
    booking = book(client, user_headers, event["id"])
    assert cancel(client, admin_headers, booking["id"]).status_code == 403


def test_cannot_cancel_after_event_started(client, db, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event["id"], 2)
    db.get(Event, event["id"]).starts_at = utcnow() - timedelta(minutes=1)  # event has now started
    db.commit()
    res = cancel(client, user_headers, booking["id"])
    assert res.status_code == 400 and "started" in res.json()["detail"]
    assert db.get(Booking, booking["id"]).status == "confirmed"
    mine = client.get("/api/bookings/me", headers=user_headers).json()
    assert mine[0]["can_cancel"] is False


def test_cancel_unknown_booking_and_requires_auth(client, user_headers):
    assert cancel(client, user_headers, 999).status_code == 404
    assert client.post("/api/bookings/1/cancel").status_code == 401


def test_cancelled_seats_can_be_rebooked(client, make_user, user_headers, create_event):
    other = make_user("other@example.com")
    event = create_event(seats_available=2)
    booking = book(client, user_headers, event["id"], 2)
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=other).status_code == 400
    cancel(client, user_headers, booking["id"])
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=other).status_code == 201
