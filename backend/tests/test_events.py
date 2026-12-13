from datetime import timedelta

from app.clock import utcnow


def iso(days):
    return (utcnow() + timedelta(days=days)).isoformat() + "Z"


# ---- create ----
def test_admin_can_create_event(client, admin_headers, event_payload):
    res = client.post("/api/events", json=event_payload(), headers=admin_headers)
    assert res.status_code == 201
    body = res.json()
    assert body["id"] and body["code"] == "EVT-1" and body["seats_available"] == 10
    assert body["starts_at"].endswith("Z")


def test_non_admin_cannot_create_event(client, user_headers, event_payload):
    assert client.post("/api/events", json=event_payload(), headers=user_headers).status_code == 403


def test_duplicate_code_rejected_regardless_of_case(client, admin_headers, event_payload, create_event):
    create_event()
    res = client.post("/api/events", json=event_payload(code=" evt-1 "), headers=admin_headers)
    assert res.status_code == 409 and "EVT-1" in res.json()["detail"]


def test_create_event_validation(client, admin_headers, event_payload):
    for bad in ({"price": -1}, {"seats_available": -5}, {"category": "party"}, {"name": ""}):
        assert client.post("/api/events", json=event_payload(**bad), headers=admin_headers).status_code == 422


# ---- list / search ----
def test_list_returns_only_upcoming_sorted_by_date(client, create_event, past_event):
    create_event(code="B", starts_at=iso(9))
    create_event(code="A", starts_at=iso(2))
    res = client.get("/api/events", headers=client_headers(client))
    assert [e["code"] for e in res.json()] == ["A", "B"]


def client_headers(client):
    client.post("/api/auth/register", json={"name": "R", "email": "r@example.com", "password": "Passw0rd!"})
    token = client.post("/api/auth/login", json={"email": "r@example.com", "password": "Passw0rd!"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_list_can_include_past_events(client, user_headers, past_event):
    res = client.get("/api/events?include_past=true", headers=user_headers)
    assert [e["code"] for e in res.json()] == ["OLD-1"]


def test_search_by_name_and_venue_is_case_insensitive_partial(client, user_headers, create_event):
    create_event(code="A", name="Jazz Night", venue="Lakeside")
    create_event(code="B", name="Rock Night", venue="Arena")
    assert [e["code"] for e in client.get("/api/events/search?name=jazz", headers=user_headers).json()] == ["A"]
    assert [e["code"] for e in client.get("/api/events/search?venue=ARENA", headers=user_headers).json()] == ["B"]


def test_search_by_category(client, user_headers, create_event):
    create_event(code="A", category="sports")
    create_event(code="B", category="theatre")
    res = client.get("/api/events/search?category=sports", headers=user_headers)
    assert [e["code"] for e in res.json()] == ["A"]
    assert client.get("/api/events/search?category=bogus", headers=user_headers).status_code == 422


def test_search_by_price_range(client, user_headers, create_event):
    create_event(code="A", price=50)
    create_event(code="B", price=150)
    create_event(code="C", price=500)
    res = client.get("/api/events/search?min_price=100&max_price=200", headers=user_headers)
    assert [e["code"] for e in res.json()] == ["B"]


def test_search_by_date_range(client, user_headers, create_event):
    create_event(code="A", starts_at=iso(2))
    create_event(code="B", starts_at=iso(10))
    create_event(code="C", starts_at=iso(30))
    params = {"date_from": iso(5), "date_to": iso(15)}
    res = client.get("/api/events/search", params=params, headers=user_headers)
    assert [e["code"] for e in res.json()] == ["B"]


def test_search_combines_filters(client, user_headers, create_event):
    create_event(code="A", category="concert", price=100)
    create_event(code="B", category="concert", price=900)
    res = client.get("/api/events/search?category=concert&max_price=200", headers=user_headers)
    assert [e["code"] for e in res.json()] == ["A"]


def test_search_rejects_inverted_ranges(client, user_headers):
    assert client.get("/api/events/search?min_price=9&max_price=1", headers=user_headers).status_code == 400
    params = {"date_from": iso(9), "date_to": iso(1)}
    assert client.get("/api/events/search", params=params, headers=user_headers).status_code == 400


# ---- update ----
def test_admin_can_update_event_partially(client, admin_headers, create_event):
    event = create_event()
    res = client.put(f"/api/events/{event['id']}", json={"name": "Renamed", "price": 250}, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Renamed" and res.json()["price"] == 250 and res.json()["venue"] == "Main Arena"


def test_update_to_existing_code_rejected_but_own_code_allowed(client, admin_headers, create_event):
    create_event(code="A")
    b = create_event(code="B")
    assert client.put(f"/api/events/{b['id']}", json={"code": "a"}, headers=admin_headers).status_code == 409
    assert client.put(f"/api/events/{b['id']}", json={"code": "B"}, headers=admin_headers).status_code == 200


def test_update_requires_admin_and_existing_event(client, admin_headers, user_headers, create_event):
    event = create_event()
    assert client.put(f"/api/events/{event['id']}", json={"name": "x"}, headers=user_headers).status_code == 403
    assert client.put("/api/events/999", json={"name": "x"}, headers=admin_headers).status_code == 404


# ---- delete ----
def test_admin_can_delete_event(client, admin_headers, user_headers, create_event):
    event = create_event()
    assert client.delete(f"/api/events/{event['id']}", headers=admin_headers).status_code == 204
    assert client.get("/api/events", headers=user_headers).json() == []


def test_delete_requires_admin_and_blocked_by_confirmed_bookings(client, admin_headers, user_headers, create_event):
    event = create_event()
    assert client.delete(f"/api/events/{event['id']}", headers=user_headers).status_code == 403
    client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=user_headers)
    assert client.delete(f"/api/events/{event['id']}", headers=admin_headers).status_code == 409
    assert client.delete("/api/events/999", headers=admin_headers).status_code == 404


# ---- add seats ----
def test_admin_can_add_seats(client, admin_headers, create_event):
    event = create_event(seats_available=10)
    res = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=admin_headers)
    assert res.status_code == 200 and res.json()["seats_available"] == 60


def test_add_seats_validation_and_permissions(client, admin_headers, user_headers, create_event):
    event = create_event()
    url = f"/api/events/{event['id']}/add-seats"
    assert client.post(url, json={"seats": 5}, headers=user_headers).status_code == 403
    for bad in (0, -3, 2.5, "7"):
        assert client.post(url, json={"seats": bad}, headers=admin_headers).status_code == 422
    assert client.post("/api/events/999/add-seats", json={"seats": 5}, headers=admin_headers).status_code == 404
