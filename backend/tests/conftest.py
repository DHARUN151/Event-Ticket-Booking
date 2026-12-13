"""Shared fixtures: isolated on-disk SQLite per test, API client, auth helpers."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app import database
from app.clock import utcnow
from app.database import get_db, make_engine
from app.main import app
from app.models import Event, Role, User
from app.security import hash_password


@pytest.fixture()
def session_factory(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    database.Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    yield factory
    engine.dispose()


@pytest.fixture()
def db(session_factory):
    with session_factory() as session:
        yield session


@pytest.fixture()
def client(session_factory):
    def override():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def _login(client, email, password):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.text
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


@pytest.fixture()
def make_user(db, client):
    def factory(email="user@example.com", role=Role.USER.value, password="Passw0rd!"):
        db.add(User(name="Test", email=email, role=role, password_hash=hash_password(password)))
        db.commit()
        return _login(client, email, password)

    return factory


@pytest.fixture()
def admin_headers(make_user):
    return make_user("admin@example.com", Role.ADMIN.value)


@pytest.fixture()
def user_headers(make_user):
    return make_user("user@example.com")


@pytest.fixture()
def event_payload():
    def factory(**overrides):
        payload = {
            "code": "EVT-1", "name": "Rock Night", "venue": "Main Arena", "category": "concert",
            "starts_at": (utcnow() + timedelta(days=5)).isoformat() + "Z",
            "price": 100.0, "seats_available": 10,
        }
        payload.update(overrides)
        return payload

    return factory


@pytest.fixture()
def create_event(client, admin_headers, event_payload):
    def factory(**overrides):
        res = client.post("/api/events", json=event_payload(**overrides), headers=admin_headers)
        assert res.status_code == 201, res.text
        return res.json()

    return factory


@pytest.fixture()
def past_event(db):
    """Inserted directly (bypassing the API) so tests can exercise 'already started' rules."""
    event = Event(code="OLD-1", name="Old Show", venue="Hall", category="theatre",
                  starts_at=utcnow() - timedelta(hours=1), price=50, seats_available=10)
    db.add(event)
    db.commit()
    return event
