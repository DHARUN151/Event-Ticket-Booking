# CLAUDE.md

Guidance for Claude (or any AI assistant) working in this repository.

## Project
Full-stack **Event Ticket Booking System** (Incubyte TDD kata). Users register/login (JWT), browse and search
events, book/cancel tickets. Admins manage events and seats.

## Layout
```
backend/            FastAPI + SQLAlchemy + SQLite (file DB) + pytest
  app/
    main.py         app factory, CORS, error handler
    config.py       env-based settings
    database.py     engine / session / Base
    models.py       User, Event, Booking
    schemas.py      Pydantic DTOs (UtcDateTime: input -> naive UTC, output -> "...Z")
    security.py     bcrypt + JWT
    deps.py         get_current_user, require_admin
    errors.py       AppError hierarchy (400/401/403/404/409)
    clock.py        utcnow() – the only source of "now"
    routers/        thin HTTP layer (auth, events, bookings)
    services/       ALL business rules (auth, event, booking) – no HTTP concerns
    seed.py         demo data + admin user
  tests/            pytest suite (API-level, isolated SQLite file per test)
frontend/           React 18 + Vite + Tailwind 3 + react-router
  src/api/client.js     fetch wrapper + endpoint functions
  src/context/          AuthContext, ToastContext
  src/components/       Navbar, EventCard, BookModal, SearchFilters, ProtectedRoute
  src/pages/            AuthPage, EventsPage, BookingsPage, AdminPage
docs/               TDD workflow + test report
prompts/            AI chat history (must be raw exports – see README)
```

## Commands
```bash
# backend (from backend/)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.seed                 # demo data (admin@example.com / Admin@12345)
uvicorn app.main:app --reload      # http://localhost:8000/docs
pytest                             # tests + coverage

# frontend (from frontend/)
npm install && npm run dev         # http://localhost:5173
npm test && npm run build
```

## Workflow rules
1. **TDD is mandatory.** Write a failing test first (commit `test:`), make it pass with minimal code
   (commit `feat:`/`fix:`), then refactor (commit `refactor:`). Never add behaviour without a test.
2. Business rules live in `services/`. Routers only parse input, call a service, and shape output.
3. Raise `AppError` subclasses from services; never `HTTPException` there.
4. Error responses always look like `{"detail": "<human readable message>"}`.
5. Use `app.clock.utcnow()` – never `datetime.now()` / `utcnow()` directly.
6. Datetimes are stored as naive UTC and serialised with a trailing `Z`.
7. Seat changes MUST use atomic SQL updates (`seats_available = seats_available ± n`), never read-modify-write.
8. Keep functions small, name things clearly, comment the *why*.

## Business rules (source of truth: the kata brief)
- Event `code` unique (case-insensitive, stored upper-case) → 409 on create/update clash.
- `tickets` must be a strict int >= 1 and <= seats available; otherwise 4xx and seats unchanged.
- Past/started events cannot be booked.
- Booking stores user, event, tickets, unit price snapshot, total, booked_at, status.
- Cancel: owner only (403 otherwise), before start only, not twice (409); returns seats.
- Admin-only: create/update/delete event, add-seats. Delete blocked while confirmed bookings exist (409).
- Admins are created only by the seed script; registration always yields role `user`.

## Commit conventions
Conventional commits (`test:`, `feat:`, `fix:`, `refactor:`, `docs:`, `chore:`).
For any commit where AI helped, add a trailer after two blank lines:
`Co-authored-by: Claude <noreply@anthropic.com>`

## Don'ts
- Don't commit `.env`, `*.db`, `node_modules`, or secrets. Set `SECRET_KEY` in production.
- Don't edit or summarise anything inside `prompts/` – it must be raw exports.
