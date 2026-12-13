import pytest


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats(client, headers, event_id):
    return next(e for e in client.get("/api/events?include_past=true", headers=headers).json() if e["id"] == event_id)["seats_available"]


def test_booking_creates_record_and_decrements_seats(client, user_headers, create_event):
    event = create_event(price=120.5, seats_available=10)
    res = book(client, user_headers, event["id"], 3)
    assert res.status_code == 201
    body = res.json()
    assert body["tickets"] == 3 and body["status"] == "confirmed"
    assert body["unit_price"] == 120.5 and body["total_price"] == 361.5
    assert body["booked_at"].endswith("Z") and body["event_id"] == event["id"]
    assert seats(client, user_headers, event["id"]) == 7


def test_booking_can_take_all_remaining_seats(client, user_headers, create_event):
    event = create_event(seats_available=4)
    assert book(client, user_headers, event["id"], 4).status_code == 201
    assert seats(client, user_headers, event["id"]) == 0


@pytest.mark.parametrize("bad", [0, -1, 1.5, "2", None, True])
def test_invalid_ticket_counts_rejected_and_seats_unchanged(client, user_headers, create_event, bad):
    event = create_event(seats_available=10)
    assert book(client, user_headers, event["id"], bad).status_code == 422
    assert seats(client, user_headers, event["id"]) == 10


def test_missing_ticket_field_rejected(client, user_headers, create_event):
    event = create_event()
    assert client.post(f"/api/events/{event['id']}/book", json={}, headers=user_headers).status_code == 422


def test_cannot_book_more_than_available(client, user_headers, create_event):
    event = create_event(seats_available=3)
    res = book(client, user_headers, event["id"], 4)
    assert res.status_code == 400 and "3" in res.json()["detail"]
    assert seats(client, user_headers, event["id"]) == 3


def test_sold_out_event_rejected(client, user_headers, create_event):
    event = create_event(seats_available=0)
    res = book(client, user_headers, event["id"], 1)
    assert res.status_code == 400 and "sold out" in res.json()["detail"]


def test_past_event_cannot_be_booked(client, user_headers, past_event):
    res = book(client, user_headers, past_event.id, 1)
    assert res.status_code == 400 and "started" in res.json()["detail"]


def test_booking_unknown_event_404_and_requires_auth(client, user_headers, create_event):
    assert book(client, user_headers, 999, 1).status_code == 404
    event = create_event()
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}).status_code == 401


def test_price_is_snapshotted_at_booking_time(client, admin_headers, user_headers, create_event):
    event = create_event(price=100)
    book(client, user_headers, event["id"], 2)
    client.put(f"/api/events/{event['id']}", json={"price": 999}, headers=admin_headers)
    mine = client.get("/api/bookings/me", headers=user_headers).json()
    assert mine[0]["unit_price"] == 100 and mine[0]["total_price"] == 200


def test_my_bookings_lists_only_own_newest_first(client, make_user, user_headers, create_event):
    other = make_user("other@example.com")
    event = create_event(seats_available=20)
    book(client, user_headers, event["id"], 1)
    book(client, other, event["id"], 5)
    book(client, user_headers, event["id"], 2)
    mine = client.get("/api/bookings/me", headers=user_headers).json()
    assert [b["tickets"] for b in mine] == [2, 1]
    assert all(b["can_cancel"] for b in mine) and mine[0]["event_name"] == "Rock Night"
    assert client.get("/api/bookings/me").status_code == 401
