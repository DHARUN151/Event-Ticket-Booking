"""Registration and login rules."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.errors import Conflict, Unauthorized
from app.models import Role, User
from app.schemas import LoginRequest, RegisterRequest
from app.security import create_access_token, hash_password, verify_password


def register(db: Session, data: RegisterRequest) -> User:
    email = data.email.strip().lower()
    if db.scalar(select(User).where(User.email == email)):
        raise Conflict("Email is already registered")
    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role=Role.USER.value,  # admins are created only via the seed script
    )
    db.add(user)
    db.commit()
    return user


def login(db: Session, data: LoginRequest) -> tuple[User, str]:
    user = db.scalar(select(User).where(User.email == data.email.strip().lower()))
    if user is None or not verify_password(data.password, user.password_hash):
        raise Unauthorized("Invalid email or password")
    return user, create_access_token(user.id, user.role)
