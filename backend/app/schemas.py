"""Pydantic request/response models."""
from datetime import datetime, timezone
from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, PlainSerializer

from app.models import Category


def _to_naive_utc(value: datetime) -> datetime:
    """Normalise any incoming datetime to naive UTC (naive input is assumed UTC)."""
    if value.tzinfo is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


# Incoming values are normalised; outgoing values always carry a trailing "Z".
UtcDateTime = Annotated[
    datetime,
    AfterValidator(_to_naive_utc),
    PlainSerializer(lambda d: d.isoformat() + "Z", return_type=str),
]

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


# ---------- auth ----------
class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=254)
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- events ----------
class EventCreate(BaseModel):
    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: Category
    starts_at: UtcDateTime
    price: float = Field(ge=0)
    seats_available: int = Field(ge=0, strict=True)


class EventUpdate(BaseModel):
    code: Optional[str] = Field(default=None, min_length=1, max_length=30)
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    venue: Optional[str] = Field(default=None, min_length=1, max_length=200)
    category: Optional[Category] = None
    starts_at: Optional[UtcDateTime] = None
    price: Optional[float] = Field(default=None, ge=0)


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: UtcDateTime
    price: float
    seats_available: int


class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1, strict=True)


# ---------- bookings ----------
class BookRequest(BaseModel):
    # strict: 2.5, "2" and true are rejected rather than silently coerced.
    tickets: int = Field(ge=1, strict=True)


class BookingOut(BaseModel):
    id: int
    event_id: int
    event_name: str
    event_code: str
    venue: str
    starts_at: UtcDateTime
    tickets: int
    unit_price: float
    total_price: float
    booked_at: UtcDateTime
    status: str
    can_cancel: bool
