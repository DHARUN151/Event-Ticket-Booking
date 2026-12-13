"""Small unit tests for helpers that don't need the HTTP layer."""
from datetime import datetime, timedelta, timezone

import pytest

from app.errors import Unauthorized
from app.schemas import EventCreate
from app.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_roundtrip():
    hashed = hash_password("Secret123")
    assert hashed != "Secret123" and verify_password("Secret123", hashed) and not verify_password("x", hashed)


def test_token_roundtrip_and_tamper_detection():
    token = create_access_token(42, "user")
    assert decode_access_token(token) == 42
    with pytest.raises(Unauthorized):
        decode_access_token(token[:-2] + "xx")


def test_timezone_aware_input_normalised_to_naive_utc():
    ist = timezone(timedelta(hours=5, minutes=30))
    ev = EventCreate(code="X", name="n", venue="v", category="concert", price=1, seats_available=1,
                     starts_at=datetime(2030, 1, 1, 12, 0, tzinfo=ist))
    assert ev.starts_at == datetime(2030, 1, 1, 6, 30) and ev.starts_at.tzinfo is None
