# T14: Overview page, People page and three UI fixes

- Author: Sadia Noman Tonni
- Branch: feature/t14-overview-people
- Date: 2026-12-18

## What I did
- **Overview** (`/overview`, manager and HR): four counts (leave cases, confirmed duties, questions waiting, plans approved) and a "Needs attention" list, one line per open decision (suggested duties not answered, confirmed duties without hours, no cover plan, a rule that fails, a plan waiting for approval). Each line opens the case. `attentionFor` in `OverviewPage.tsx` is a pure function.
- **People** (`/people`, manager and HR): name, role and how many duties each person holds in approved plans, from `GET /api/people`. Alphabetical, never ranked.
- **Sidebar:** "Overview" and "People" links for managers and HR only (the server still decides, 403 for others).
- **UI fixes** Nazha reported or the design hook flagged: the employee's chat turns no longer use a side stripe; `.bridge-tab` has `scroll-margin-top` so the sticky top bar does not cover it; `CasePage.tsx` updates duties from the current list, so two overlapping confirm or dismiss answers both land.

## Why
T14 on the board (the overview and People were not built). Rules 6 and 12: counts only, no ranking, no per-person output.

## How it works
The overview calls `GET /api/cases`, then `GET /api/cases/{id}` and `GET /api/cases/{id}/cover` for each case, and counts in code. No AI. No data shape or route changed, so `docs/API-CONTRACT.md` is untouched.

## How I tested it
`npm run typecheck` and `npm run build` pass; 174 backend tests pass on `main`. In Chrome against a fresh backend: the manager sees both pages (counts 2, 0, 0, 0 and the people list); the employee sees "The overview is for managers and HR" and "You cannot open the people list" (403 from the server). I did not run the Selenium suite and did not test the overview with duties and plans in the database (the seed has none), so the attention lines are not yet seen on screen.

## Not finished / known problems
- No leave calendar (an optional extra in `docs/UPDATE-2-PLAN.md`).
- One request per case; fine for a handful, ask Maruf for a summary route if cases grow.
- The cover contract (decision 35) is still not confirmed by me; that needs a person, not code.
- No stubs.
