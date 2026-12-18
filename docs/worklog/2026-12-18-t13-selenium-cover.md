# T13: Selenium cover flow end-to-end test

- Author: Nazha Tarannum Roza
- Branch: `feature/t13-selenium-cover`
- Date: 2026-12-18

## What I did
Added `e2e/test_cover_flow.py` (`test_full_cover_plan_flow_rules_lock_and_audit`) and updated `e2e/conftest.py` to isolate backend/frontend servers per test module (forcing `SHETU_AI_MODE=replay` and `GROQ_API_KEY=""` so `backend/.env` cannot interfere), using `terminate()`/`kill()` on Windows and process-group cleanup (`start_new_session`, `os.killpg`) on macOS/Linux.

## Why
Unit tests cover R3, R4, and R9 directly, and T9 covers sign-in, Role Map viewing, 403/404 panels, and sign-out, but nothing tested the full browser flow from employee duty confirmation through cover proposal (replay), rule failures and fixes, approval locking, audit logging, and HR read-only access. Switching `app_servers` from `session` to `module` scope keeps `test_cover_flow.py` moving `case-1` to `hold` from breaking `test_user_flows.py`.

## How it works
`e2e/test_cover_flow.py` drives the real React/Vite frontend and FastAPI backend through 7 steps using the seeded demo accounts and `recorded_cover.json`:
1. Employee (`u-nusrat`) confirms `duty-1` and `duty-2` and sees the Cover tab without propose, approve, or audit controls.
2. Manager (`u-shirin`) proposes cover before hours are stated: checks the `Recorded suggestion (replay)` badge, confirms R3 passes on both duties, confirms R4 fails on unknown hours, and checks approval is disabled.
3. Manager enters weekly hours (`4` and `3`) on the Map tab; both R4 checks pass and approval unlocks.
4. Manager reassigns `duty-2` to `u-tania` (`4 + 3 = 7 > 6` spare hours); R4 blocks approval and names `Tania Akter` and `7 hours`.
5. Manager updates `u-tania`'s spare hours to `7` (exact boundary); R4 passes again.
6. Manager approves the plan: checks the locked banner, disabled spare-hour and duty-hour controls, hidden approval controls, and all 6 expected audit log phrases (`confirmed a duty`, `stated the hours of a duty`, `asked for a cover plan`, `changed who holds a duty`, `recorded spare hours`, `approved the cover plan`).
7. HR (`u-farhana`) opens `/cases/case-1`, lands on `hold` (`stage-not-built`), switches to Cover, reads the locked plan and audit log, and sees no propose, approve, or spare-hours controls (R9).

During test runs, three real issues were resolved in the test helpers:
- Sticky `<header class="topbar">` intercepted clicks on `stage-tab-cover` after scrolling down the Map tab -> added `_scroll_into_view` (`block: 'center', behavior: 'instant'`) and `_click`.
- Rapid confirm clicks hit a stale closure in `CasePage.tsx` (`replaceDuty`), leaving `1 confirmed duty` in React state -> waited for duty `PATCH` completion (`performance.getEntriesByType('resource')` with `responseEnd > 0`) and for `dismiss-*` / `save-hours-*` to re-enable before continuing.
- React unmounted Rafiq's `finding-R4` row mid-poll during reassignment -> added `NoSuchElementException` and `StaleElementReferenceException` to `WebDriverWait(..., ignored_exceptions=...)`.

## How I tested it
- `python -m pytest e2e -v`: 6 passed in 18.07s (new cover flow + 5 existing T9 tests).
- `python -m pytest -q`: 143 passed in 13.10s (on the `origin/main` baseline; PR #57 separately adds 8 unit tests for the T13 rules review).

## Not finished / known problems
- Replay only: cover suggestions come from `backend/app/ai/fixtures/cover/recorded_cover.json`; this tests end-to-end plumbing and rules, not live model quality.
- `e2e/conftest.py` guards process-group teardown behind `os.name != "nt"` (`terminate()`/`kill()` on Windows); verified locally on macOS, not yet run on Windows.
- Two frontend issues spotted during E2E runs were flagged for Tonni and Maruf and left unchanged here: `scroll-margin-top` on `.bridge-tab` for the sticky `.topbar`, and a functional `setLoad(prev => ...)` updater for `replaceDuty` in `CasePage.tsx`.
- PR #57 (T13 rules deduplication review + 8 extra unit tests) is tracked separately on `feature/t13-cover-rules-review`.

## AI assistance
Used Gemini to write `e2e/test_cover_flow.py`, update `e2e/conftest.py`, debug the sticky-header click interception, `PATCH` wait timing, and stale-element poll, draft the PR description, and update these docs. Verified locally by running both `pytest` suites.
