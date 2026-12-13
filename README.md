# Stubly – Event Ticket Booking System

A full-stack event ticketing app built for the Incubyte TDD kata.

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, SQLite (file database), JWT auth, pytest
- **Frontend:** React 18, Vite, Tailwind CSS, React Router (HTML5/CSS3/Tailwind/React)
- Users register/log in, search events, book tickets and cancel bookings. Admins add, edit and delete
  events and add seats.

## Project structure
See [`CLAUDE.md`](CLAUDE.md) for the full annotated tree.

## Run locally

### Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
export SECRET_KEY="change-me"                          # optional in dev
python -m app.seed                                     # demo events + users
uvicorn app.main:app --reload                          # http://localhost:8000  (docs at /docs)
```
Seeded logins: **admin** `admin@example.com` / `Admin@12345`, **user** `demo@example.com` / `Demo@12345`.

### Frontend
```bash
cd frontend
cp .env.example .env          # VITE_API_URL=http://localhost:8000
npm install
npm run dev                   # http://localhost:5173
```

### Tests
```bash
cd backend && pytest          # 51 tests, ~92% coverage (report: docs/test-report.txt)
cd frontend && npm test
```

## API summary
| Method | Path | Access |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | public |
| POST | `/api/events` | admin |
| GET | `/api/events` (`?include_past=true`) | user |
| GET | `/api/events/search` (`name, venue, category, date_from, date_to, min_price, max_price`) | user |
| PUT / DELETE | `/api/events/{id}` | admin |
| POST | `/api/events/{id}/add-seats` `{ "seats": 50 }` | admin |
| POST | `/api/events/{id}/book` `{ "tickets": 2 }` | user |
| GET | `/api/bookings/me` | user |
| POST | `/api/bookings/{id}/cancel` | booking owner |

Errors are `{"detail": "message"}` with 400 (rule violated), 401, 403, 404, 409 (conflict) or 422 (malformed input).

## Design decisions
- **Atomic seat changes:** seats are updated with conditional SQL (`WHERE seats_available >= n`), so concurrent bookings cannot oversell.
- **Strict ticket validation:** `2.5`, `"2"`, `true`, `0`, `-1` are all rejected and seats stay unchanged.
- **Price snapshot:** each booking stores the unit price at booking time.
- **Time:** stored as naive UTC, serialised with `Z`; the UI renders in the viewer's local time.
- **Admins** come from the seed script only; registration can never grant admin.
- **Deleting an event** is blocked while confirmed bookings exist.

## Screenshots
_Add screenshots of the login page, events dashboard, booking modal, My Bookings and Admin page here
(e.g. `docs/screenshots/*.png`)._

## Test report
Latest backend run: [`docs/test-report.txt`](docs/test-report.txt) — 51 passed, 92% coverage.
Frontend: 4 unit tests (Vitest).

## TDD & Git history
See [`docs/TDD_WORKFLOW.md`](docs/TDD_WORKFLOW.md) for a Red-Green-Refactor commit plan.

## My AI Usage
> **Fill this in truthfully before submitting** – it must reflect what *you* actually did.

- **Tools used:** _e.g. Claude (claude.ai)_
- **How I used them:** _e.g. generated the initial project scaffold, FastAPI services, pytest cases and the React UI; I reviewed, ran and modified the output..._
- **Reflection:** _what AI sped up, where it was wrong or needed correction (e.g. a datetime serialisation bug that broke SQLite inserts and had to be fixed), what you learned._
- Raw chat exports are in [`prompts/`](prompts/).
