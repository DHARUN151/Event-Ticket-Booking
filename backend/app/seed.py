"""Seed an admin, a demo user and sample events:  python -m app.seed"""
import os
from datetime import timedelta

from sqlalchemy import select

from app import database
from app.clock import utcnow
from app.models import Event, Role, User
from app.security import hash_password


def run() -> None:
    database.Base.metadata.create_all(bind=database.engine)
    admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
    admin_password = os.getenv("ADMIN_PASSWORD", "Admin@12345")
    now = utcnow().replace(minute=0, second=0, microsecond=0)
    sample = [
        ("CON-001", "Neon Skies Live", "Phoenix Arena, Chennai", "concert", 10, 1499, 120),
        ("CNF-001", "DevSummit 2027", "Tech Park Auditorium, Bengaluru", "conference", 21, 3500, 300),
        ("SPT-001", "City Derby: Kings vs Royals", "Marina Stadium, Chennai", "sports", 6, 750, 5000),
        ("THR-001", "The Last Monsoon", "Kalakshetra Theatre, Chennai", "theatre", 14, 600, 80),
        ("CON-002", "Sunset Jazz Evenings", "Lakeside Gardens, Coimbatore", "concert", 30, 900, 150),
    ]
    with database.SessionLocal() as db:
        if not db.scalar(select(User).where(User.email == admin_email)):
            db.add(User(name="Admin", email=admin_email, role=Role.ADMIN.value,
                        password_hash=hash_password(admin_password)))
        if not db.scalar(select(User).where(User.email == "demo@example.com")):
            db.add(User(name="Demo User", email="demo@example.com", role=Role.USER.value,
                        password_hash=hash_password("Demo@12345")))
        for code, name, venue, cat, days, price, seats in sample:
            if not db.scalar(select(Event).where(Event.code == code)):
                db.add(Event(code=code, name=name, venue=venue, category=cat,
                             starts_at=now + timedelta(days=days, hours=3), price=price,
                             seats_available=seats))
        db.commit()
    print(f"Seeded. Admin: {admin_email} / {admin_password}   Demo: demo@example.com / Demo@12345")


if __name__ == "__main__":
    run()
