# T11: the cover plan routes

- Author: Maruf
- Branch: feature/t11-cover-plan-routes
- Date: 2026-12-17
- Depends on: the contract proposal in `feature/update-2-plan` (T10)

## What I did
Added the cover plan to the backend: two tables (`assignments`, `availability`), the routes `GET/POST .../cover`, `PUT .../availability`, `PATCH .../assignments/{id}`, `POST .../cover/approve`, `GET .../audit` and `GET /api/people`, and `hours_per_week` on the existing duty route. The stage `cover` is new. Seed data gives case-1 spare hours for three colleagues. The screen layout of the later frontend follows the Congress build, our team's parallel project.

## Why
The project update needs a working backend for the Cover tab (docs/UPDATE-2-PLAN.md).

## How I tested it
`python -m pytest` from the repository root: 110 passed (94 before, 16 new). The new tests cover the propose, gap, overload and unknown-hours cases, approval and locking, the audit log, the people count, permissions for each role, and the boundaries of R3 and R4.

## Stubs
- `STUB(T12)`: `propose_cover` in `backend/app/cover_stubs.py` is plain code, not an AI. Mahadi's real one replaces it.
- `STUB(T13)`: R3, R4 and R9 are stand-ins in the same file. Nazha's real rules replace them. Both swaps are one import in `routes/cover.py`; delete `cover_stubs.py` afterwards.

## Not finished / known problems
- The contract is a proposal. Do not merge before Tonni, Mahadi and Nazha have seen it.
- Existing local databases get the new tables on the next start, but need `python -m app.seed` for the spare hours.
- A colleague still gets 403 on a case; a "My duties" view is not part of this change.
