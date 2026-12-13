# TDD workflow & suggested commit plan

The reviewers want a visible Red → Green → Refactor history. This project ships as a finished
snapshot, so **recreate the history yourself** by building it feature by feature. A suggested sequence
(each `test:` commit must fail first; run `pytest` to confirm RED before implementing):

| # | RED (`test:`) | GREEN (`feat:`) | REFACTOR |
|---|---------------|-----------------|----------|
| 1 | health + register happy path | models, schemas, auth service, register route | extract hashing to `security.py` |
| 2 | login + token + protected route | JWT + `deps.py` | split routers/services |
| 3 | admin creates event, non-admin 403 | event create + `require_admin` | |
| 4 | duplicate event code → 409 | code normalisation + uniqueness check | `_ensure_code_free` helper |
| 5 | list upcoming only, sorted | `list_events` | |
| 6 | search by name/venue/category | filters | `EventFilters` dataclass |
| 7 | search by price & date range, inverted range 400 | range filters | |
| 8 | update / delete event | update, delete (+ confirmed-booking guard) | |
| 9 | add seats | atomic increment | |
| 10 | booking: record, total price, seats decrease | `book_tickets` | |
| 11 | invalid ticket counts (0, -1, 1.5, "2"), over-capacity, sold out | strict schema + checks | |
| 12 | past events not bookable | start-time check | |
| 13 | my bookings | list + `to_out` | |
| 14 | cancel: owner only, once, before start, seats returned | `cancel_booking` | |
| 15 | frontend utils/API client tests | client + UI pages | componentise |

Commit message template (AI-assisted commits need the trailer after two blank lines):

```
test: reject non-integer ticket counts

Wrote the failing parametrised test by hand; used an AI assistant to suggest edge cases.


Co-authored-by: <AI Tool Name> <email@users.noreply.github.com>
```
