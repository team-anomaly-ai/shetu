# Team Board: who is doing what, and what depends on what

This is the live coordination file for the four members and their AI assistants. It answers three questions before anyone writes code:

1. **What is each person building right now?**
2. **What must exist first** before my part can work?
3. **Has that part actually been merged, or only planned?**

Keep it short and true. If this file disagrees with GitHub, **GitHub wins**: check `origin/main`, open pull requests and Issues, then fix this file.

Last updated: 2026-12-19. The owners below are **confirmed**: all four members accepted their areas on 23 November 2026 (reported by Maruf). The shared contract (`docs/API-CONTRACT.md`) is **agreed** (23 November 2026).

## How to use this file (members and AI assistants)

**Before you start any task**

1. Run `git fetch` and compare with `origin/main`. Your local copy may be old.
2. Find your row in "Work items". Read the **Needs** column.
3. For every item in **Needs**, look at its **Status** *and* confirm it on `origin/main` (is the code or file really there?). A board row can lag; merged code does not.
4. Decide, using the rules in `AGENTS.md`, section "Coordinate before you act":
   - **Everything you need is merged:** build against the real thing.
   - **A thing you need is not merged yet:** do **not** build the other person's part and do **not** guess. Build against the written contract (`docs/API-CONTRACT.md`) using a stub or fixture, mark your row **Blocked on T#** (or **In progress, using a stub for T#**), and tell the owner in the Issue.
   - **The contract is missing something you need:** propose the change (see "Changing a shared interface" in `AGENTS.md`). Never silently invent a field.
5. Set your row to **In progress** (your own pull request).

**While you work.** If your plan changes (a different file, a renamed field, a new dependency), update your row in the same pull request.

**When you finish.** Set the row to **In review** when you open the pull request, and to **Done** after it is merged. Add a line to the Handoff log if someone else is waiting for this. Say in the worklog what the next person can now rely on.

**Status words:** `Not started` · `In progress` · `Blocked` · `In review` · `Done` (merged to `main`).

## People and areas

| Person | Area (primary owner) | May help with | Confirmed? |
|---|---|---|---|
| Sadia Noman Tonni | Frontend and UI/UX (React/Vite) | the API calls; Selenium flows | confirmed |
| Ahmad Maruf Hossain (Maruf) | Full stack: FastAPI, SQLite, sign-in and permissions, routes, wiring everything together | gateway wiring; the frontend's API use; everyone's reviews | confirmed |
| Mohammad Mahadi Hasan | AI: gateway, replay, prompts, evidence extraction, model comparison | the synthetic cases; wiring into the routes | confirmed |
| Nazha Tarannum Roza | Rules and quality: plain-Python rules, pytest, Selenium, CI, synthetic cases | the screens' Selenium; the cases | confirmed |

One person is **primary** for each area. Others may help, but the primary owner decides how their module works and explains it to the instructor.

## Work items

Target: the 10 to 15% progress presentation on **Thursday 26 November 2026**. IDs are stable; never reuse one.

| ID | Work item | Owner | Status | Needs | Produces (what others rely on) | Issue / PR |
|---|---|---|---|---|---|---|
| T1 | Backend skeleton: health route, seeded synthetic accounts, sign-in, `GET /api/cases/{id}` with a permission check (colleague gets 403) | Maruf | Done (merged, PR #23); repository and API status refresh merged (#76); browser health and reference in Issue #77 | nothing | The running API and the case route in `docs/API-CONTRACT.md`; `backend/app/models.py` (User, Case, Duty) | branch PR #23 |
| T2 | Frontend skeleton: login screen and the case page in the Shetu look | Tonni | In review (pull request for Issue #28; no stubs) | T1 (merged, with names and the case list from PR #29) | A running React + TypeScript app in `frontend/`: sign-in, the case list from `GET /api/cases`, `GET /api/cases/{id}` shown with names and its Role Map, error screens for 401, 403 and 404; `src/api/types.ts` and `src/api/client.ts` for T6 to reuse | Issue #28, branch `feature/28-frontend-skeleton`; restyled after Congress in the "Congress look" pull request |
| T3 | AI gateway: interface, replay adapter, first prompt and its Pydantic schema, one Banglish fixture | Mahadi | Done (merged, PR #25) | the Duty shape in the contract | `extract_duties(turns, job_description_lines)` in `backend/app/ai/gateway.py`, working in replay mode only (no live model yet). Returns `ExtractResult` (see the contract, section 3) or raises `GatewayError` | Issue #22, branch `feature/22-ai-gateway-replay` |
| T4 | Rules R1 (quote check) and R2 (confirmation) as plain functions with tests; pytest set-up and a CI workflow | Nazha | Done (merged, PR #21) | the Duty shape in the contract | `check_quote(...)`, `counts_as_fact(...)` / `can_count(...)`, pytest & CI in `backend/app/rules/evidence.py` | branch `feature/t4-evidence-rules` |
| T5 | Interview route: employee reply goes through the gateway, the rules, then SQLite; one audit event on confirm | Maruf | In review (PR for T5; replay mode) | T1, T3, T4 | `POST /api/cases/{id}/interview/reply` | |
| T6 | Frontend interview screen: reply box, duties with evidence labels, confirm and dismiss | Tonni | Built by Maruf for Tonni (pull request `feature/t14-cover-screens`, Tonni is co-author); needs her review. Confirm, dismiss and hours are there too | T2, T5 (stub until merged) | The employee MAP screen | |
| T7 | First three synthetic cases with answer keys | Nazha | Done (merged, PR #24) | nothing | `eval/cases/` (English, Banglish, Bangla) + `eval/loader.py` & tests | branch `feature/t7-synthetic-cases` |
| T8 | Replay fixtures for the three synthetic cases and a gateway check against their answer keys | Mahadi | Done (merged, PR #39) | T3, T7 | Replay replies for the English, Banglish and Bangla cases in `eval/cases/`; the default replay adapter reads every file in `backend/app/ai/fixtures/replay/` | Issue #30, branch `feature/30-replay-cases` |
| T9 | Selenium end-to-end browser test suite for sign-in, Role Map view, 403 enforcement, and sign-out | Nazha | Done (merged, PR #35) | T1, T2 | `e2e/conftest.py` & `e2e/test_user_flows.py` (`python -m pytest e2e -v`) | PR #35 |
| T10 | Decision 35 and the contract for the cover plan: assignments and availability shapes, the cover routes, the `cover` stage | Maruf | Merged in #41 as a proposal; the other three have not confirmed it | the three decisions in the plan | The Assignment, Availability, Finding and Cover plan shapes in `docs/API-CONTRACT.md` | |
| T11 | Cover, availability, audit and people routes, seed data and tests | Maruf | Done (merged, #43); Nazha's review points are fixed; T12 merged in #55; T13 rules in review | T10; T12 and T13 (stub until merged) | `GET/PUT/PATCH/POST` cover routes, `GET .../audit`, `GET /api/people` | |
| T12 | `propose_cover` gateway task: schema, prompt, replay replies for the three synthetic cases, tests | Mahadi | In review (replay only) | T10 (Assignment shape) | `propose_cover(duties, candidates)` in `backend/app/ai/gateway.py`; recorded answers per duty title in `backend/app/ai/fixtures/cover/` | Issue #54, branch `feature/t12-propose-cover` |
| T13 | Rules R3 (coverage by date), R4 (weekly capacity), R9 (only the manager approves) with tests; then a Selenium cover flow | Nazha | Rules merged (#56); review follow-up (#57, deduplication + 8 extra tests) in review. Selenium cover flow (`e2e/test_cover_flow.py`, module-scoped `e2e/conftest.py`, 6 E2E tests passing) in review on `feature/t13-selenium-cover` | T10 (Assignment and Availability shapes) | `backend/app/rules/` functions for R3, R4, R9; `e2e/test_cover_flow.py` | PR #57; `feature/t13-selenium-cover` |
| T14 | Frontend: T6 first, then the overview, the Cover tab and the audit log, ported from the Congress screens | Tonni | Cover tab, rules list, approval, spare hours, audit log and the four-stage bridge built by Maruf for Tonni (same pull request). Overview (numbers and needs-attention list) and People page built by Tonni on `feature/t14-overview-people`. Redesign from Congress: shell, sign-in and case list done (items 2 to 4), case page next. **Not built:** the leave calendar | T5 (merged); T11 for the Cover tab | The Map, overview, Cover and audit screens | |

When a row needs more than the Thursday scope, add it below with the next free ID.

## Who owns which files

The primary owner decides how their files work. Others may read them, call them, and open a small pull request to them; they do not rewrite them. GitHub asks the owner to review changes to their files (`.github/CODEOWNERS`).

| Path | Owner | Notes |
|---|---|---|
| `frontend/` | Tonni | the React app, all screens and styles |
| `backend/app/ai/` | Mahadi | gateway, prompts, replay adapter, fixtures |
| `backend/app/rules/` | Nazha | plain-Python rules; no database or HTTP imports |
| `backend/tests/` | Nazha owns the set-up; each person writes tests for their own module | `test_conventions.py` guards the project layout |
| `.github/workflows/`, `pytest.ini`, `eval/` | Nazha | CI, test config, synthetic cases |
| `backend/app/` (everything else: `main.py`, `routes/`, `models.py`, `schemas.py`, `security.py`, `db.py`, `seed.py`, `config.py`) | Maruf | the routes call the gateway and the rules; the models match the contract |
| `docs/` | shared | see "Shared files, and how to edit them" in `AGENTS.md` |

## Requests waiting for a person

Things another person needs from you, in one place every AI assistant reads at the start of a session. Add a row when you ask; remove it when it is done (and add a Handoff log line saying so). Newest at the bottom.

| Since | For | From | What is needed | Where |
|---|---|---|---|---|
| 2026-11-26 | everyone | Maruf | **After you pull `main` (PR #32, the interview route):** in `backend/` run `pip install -r requirements-dev.txt` and **`python -m app.seed`** (safe to repeat; an older `shetu.db` has no job description lines, so the interview route answers `502 unknown_source_line`), and in `frontend/` run `npm install`. Then `python -m pytest -q` from the repo root should show 80 passed. Delete this row once you have done it, and add a Handoff line saying so. | PR #32 |
| 2026-12-17 | Maruf | Nazha | Thank you for the review of #43. Fixed in the review-fixes pull request: an approved plan now locks spare hours, duty hours and duty confirmation (409 `plan_already_approved`); R4 gives a failing finding for an assignment to a duty that is no longer confirmed; assignment dates must stay inside the leave; `propose_cover` gateway errors become 502 or 503; the contract now lists the dict keys and all the error codes. Please read the contract again, and tell me what is still missing before you sign it off. Your R4 follow-ups (partial weeks, overlapping duties, float tolerance) stay with you in T13. |
| 2026-12-18 | Tonni | Maruf | **Redesign every screen from the Congress build, top to bottom, one screen per pull request.** Read `docs/REDESIGN-FROM-CONGRESS.md` first: it maps each Congress screen to our file, gives the order (shell, sign-in, list, case page, MAP, COVER first, for Sunday), and lists what must not change (the API, the Selenium hooks, the product rules). Congress repository: `team-anomaly-ai/shetu-congress`, live at https://shetu-congress.vercel.app. If a Congress screen needs something our API does not give, leave it out and add a row here for Maruf. | `docs/REDESIGN-FROM-CONGRESS.md` |
| 2026-12-19 | Maruf | Tonni | Case list redesign (item 4) leaves out three things the Congress leaves page has, because our API has no data or route for them: a stored leave **status** including `closed` (the list derives Planning, Cover approved and Returning from `stage`), a **`job_title`** on `CaseSummary` and on a person, and a **create-leave** route for the "New leave" button. Tell Tonni if you want any of them; no change is needed for the demo. |

## Handoff log

Append only; newest at the bottom. One line each: date, who to who, what is now ready or what is needed, link.

| Date | From | To | Note |
|---|---|---|---|
| 2026-11-23 | Maruf | everyone | Board and contract created. |
| 2026-11-23 | Maruf | everyone | All four members accepted their areas; the owners on this board are confirmed. The contract is agreed, as accepted by Maruf for the team. Each owner should still read their part and raise a problem early. |
| 2026-11-23 | Maruf | Tonni | T1 is built: sign-in, `GET /api/me`, `GET /api/cases/{id}`, demo accounts. Use the Vite proxy from `backend/README.md` so the session cookie works. Added `POST /api/logout` and `GET /api/me` to the contract. |
| 2026-11-23 | Maruf | Mahadi, Nazha | The Duty table is in `backend/app/models.py` with the contract's field names; build `extract_duties` and the rules against those names. |
| 2026-11-24 | Nazha | Maruf, Mahadi | T4 (`check_quote`, `counts_as_fact` / `can_count`, pytest, and CI) implemented and tested in `feature/t4-evidence-rules` (merged in PR #21). |
| 2026-11-24 | Maruf | Nazha | Reviewed T4: good. T1 and T4 now meet in one branch: the backend is imported as `app...` (not `backend.app...`), `pytest.ini` has `pythonpath = backend`, and `backend/__init__.py` is gone. All 28 tests pass from the repo root and from `backend/`. Please keep that name in new code. Suggestions for `check_quote`: ignore case, and require a minimum quote length. Your `CODE-EXPLANATION.md` section can go in `docs/CODE-EXPLANATION.md` (it arrives with T1). |
| 2026-11-24 | Maruf | everyone | New guards against conflicts: `.gitattributes` (LF endings; AI-USAGE.md and DECISIONS.md keep both sides' rows), `.github/CODEOWNERS`, `backend/tests/test_conventions.py` (import name, header, no reason field), CI runs once per pull request. Rules: `AGENTS.md`, "Project layout and names" and "Avoiding conflicts". |
| 2026-11-24 | Maruf | everyone | T1 and T4 are merged to `main` (PRs #23 and #21). Pull `main`. Backend: run it from `backend/` (see `backend/README.md`), import as `app...`. Tonni: T2 can start against the real API now. Mahadi: T5 will call your `extract_duties` once #25 is merged. |
| 2026-11-24 | Maruf | Mahadi, Nazha | Reviewed PRs #25 and #24; comments posted on both, and the requests are in "Requests waiting for a person". Mahadi and Nazha must agree the job description line format and how to label a job description duty the employee never mentioned. I (Maruf) acknowledged the T3 contract change on #25. |
| 2026-11-24 | Nazha | Mahadi, Maruf | T7 first three synthetic cases with answer keys (`eval/cases/`, English/Banglish/Bangla) updated to `id: jd-1` format and strict 3-way evidence partitioning (`said` / `documented` / `suggested`) in `feature/t7-synthetic-cases`. |
| 2026-11-25 | Tonni | Maruf, Nazha | T2 frontend skeleton built against the real T1 API (React, Vite, TypeScript, React Router 8). Maruf: I asked for case names and a case list on Issue #28. Nazha: the screens have `data-testid` hooks for Selenium (`demo-u-nusrat`, `sign-in-submit`, `case-page`, `case-forbidden`, `duty-<id>`, `sign-out`); see `frontend/README.md`. |
| 2026-11-25 | Maruf | Tonni | Added what your Issue #28 asked for: `employee_name` and `manager_name` on a case, and `GET /api/cases` (the cases the signed-in user may read; a colleague gets an empty list). Contract and `backend/README.md` updated. Switch the page to the list and the names once it is merged. TypeScript is approved (comment on #28). |
| 2026-11-25 | Maruf | Nazha | PRs #24 and #27 are merged. T7 is Done; I removed your request row, which is finished. Thank you for the quick fixes. |
| 2026-11-28 | Tonni | Nazha, Maruf | Frontend restyled after the Congress build (pull request "Congress look"). All Selenium hooks are kept (`demo-<userId>`, `sign-in-submit`, `sign-in-error`, `case-page`, `case-card-<id>`, `cases-empty`, `case-forbidden`, `duty-<id>`, `signed-in-name`, `sign-out`). Nazha: please run e2e/ against it. Maruf: the fonts load from Google Fonts (decision 34), please confirm for the team. |
| 2026-11-24 | Mahadi | Maruf | T3 (`extract_duties`, replay adapter, one Banglish fixture) is ready for review in Issue #22. The route (T5) gets an `ExtractResult`: `mode`, `next_question`, and `duties` as **DraftDuty** (title, evidence_type, quote, source_line_id). A DraftDuty is not a full Duty: you add `id`, `case_id` and `confirmation="pending"`. Catch `GatewayError` (it has `code` and `detail`, like the contract Error). I added the DraftDuty and ExtractResult shapes to the contract, section 3. `SHETU_AI_MODE=live` raises `live_not_configured` until a live adapter exists. |
| 2026-11-24 | Mahadi | Nazha | T3 adds `pydantic` as a runtime dependency (it is in the agreed stack). Your `backend/requirements-dev.txt` and CI install only pytest, so once PR #21 is merged I will add one `pydantic` line to that file in the T3 pull request. Please do not restructure the requirements files before then. The replay fixture is `backend/app/ai/fixtures/replay/banglish_credit_pre_meeting.json`; T7 cases can reuse its shape. The gateway does not call your `check_quote`: the route calls it on each `said` duty. |
| 2026-11-25 | Mahadi | Maruf, Nazha | PR #25 (T3): Maruf's three requests are done. Imports are `from app...` (5 files); `origin/main` is merged (kept main's `requirements-dev.txt`, both `CODE-EXPLANATION.md` sections, and both sides' rows); `python -m pytest` passes from the repo root (51 tests). Job description lines: the gateway's `JdLine` is `id` with a lowercase label like `jd-1`, as Maruf suggested. Labels: `said` = the employee's own words (quote only), `documented` = it is in the job description (source line only, even if the employee never mentioned it), `suggested` = an AI guess (neither). Nazha: please use that split and `id`/`jd-1` in the answer keys. The retry-once point waits for the live adapter. |
| 2026-11-26 | Tonni | Maruf | Done: my request for case names and a case list (#29). The app now opens the list from `GET /api/cases` after sign-in and shows `employee_name` and `manager_name`. Thank you. |
| 2026-11-26 | Maruf | Tonni | T5 is built (in review): `POST /api/cases/{id}/interview/reply` and `PATCH /api/cases/{id}/duties/{duty_id}`; the reply returns `mode`, `next_question`, `duties` (the whole Role Map), `downgraded` and `fact_count`. For T6: show `mode` plainly (it says "replay" until a live model exists), show `downgraded` titles (an AI claim that failed the quote check), and let the employee confirm or dismiss each duty. **After you pull, run `python -m app.seed` again in `backend/` (it only adds what is missing); an older `shetu.db` has no job description lines and the interview route would answer `502 unknown_source_line`.** Try it as `u-sabbir` on `case-2` (see `backend/README.md`). Full shapes: `docs/API-CONTRACT.md`. |
| 2026-11-26 | Maruf | Mahadi | T5 calls your `extract_duties` for real and maps `GatewayError` to 422 (`bad_input`), 502 (`invalid_reply`, `unknown_source_line`, `replay_*`) and 503 (`live_not_configured`, `bad_mode`). Case-1 and case-2 now have jd-1 to jd-4 in the database; jd-3 is the line your fixture cites. For T8: the job description lines come from the `job_description_lines` table. |
| 2026-11-26 | Maruf | Nazha | T5 calls your R1 on every "said" duty (a failed quote downgrades it to "suggested") and R2 for `fact_count`. Your two ideas for R1 (ignore case, minimum length) would change what the route accepts; please tell me the numbers you agree with Mahadi before you change it. |

| 2026-11-28 | Nazha | Maruf, Mahadi | Hardened R1 (`check_quote` in `backend/app/rules/evidence.py`) with `.casefold()` and `MIN_QUOTE_WORDS = 3` plus two unit tests in `backend/tests/test_evidence.py` (82 tests pass). |
| 2026-11-30 | Mahadi | Maruf, Nazha | T8 is in review (Issue #30). In replay mode the gateway now answers all three cases in `eval/cases/` as well as the Banglish demo sentence. The recorded quotes pass Nazha's R1 with the 3-word minimum. The replies are written from the answer keys, so they test the plumbing, not model accuracy. If a case in `eval/` changes, its entry in `synthetic_cases.json` must change too. Local setup was refreshed after PR #32 (Maruf's request). |
| 2026-12-17 | Maruf | Tonni, Mahadi, Nazha | Class 03 homework is split four ways in `docs/homework/class-03/README.md`. Each of you has a row in "Requests waiting for a person". Work on your own branch and pull request so no two people edit the same file. |
| 2026-12-17 | Maruf | Tonni, Mahadi, Nazha | T10: the cover section of `docs/API-CONTRACT.md` is **proposed** (not agreed): stage `cover`, Assignment, Availability, Finding, Cover plan, Audit event, Person, the cover, audit and people routes, `propose_cover` (Mahadi, T12) and `check_coverage`, `check_capacity`, `may_approve` (Nazha, T13). Please read it and comment on the pull request. Tonni: a fourth pier `cover` in `types.ts` and `stages.ts`. Mahadi: `rationale`, not `reason`, because the data guard bans `reason`. |
| 2026-12-17 | Maruf | Tonni, Mahadi, Nazha | **Deadline: the homework presentation and the project update are both on Sunday 20 December 2026.** So the homework pull requests must be merged by Saturday 19 December, interviews done on Friday. The plan, timeline and who presents which slide are in `docs/homework/class-03/6-presentation.md`. Maruf builds the deck on Saturday from the merged files. Do the homework before the project tasks T12 to T14. |
| 2026-12-17 | Maruf | Tonni | Maruf built T6 and most of T14 for you so the Sunday update has working screens: the interview, confirm, dismiss and hours, the four-stage bridge, the Cover tab (rules R3, R4, R9, approval, spare hours) and the audit log, in your files and in the Congress look. You are co-author on the commits. Please pull, run the app (`start-shetu.bat` or backend plus `npm run dev`), read the new files (`InterviewPanel.tsx`, `DutyControls.tsx`, `CoverPanel.tsx`, `AuditPanel.tsx`, and the changes in `CasePage.tsx`, `Bridge.tsx`, `stages.ts`) and tell me what to change. Still yours: the overview screen and the People page, and your homework (item 4 drawings, interview 1). The item 4 file now has screenshots of the real app; add your own drawings if you want. |
| 2026-12-17 | Nazha | Maruf | Done: local setup refreshed after pulling `main` (PR #32 and through `d089922`): `python -m app.seed` seeded 7 users and 2 cases, `npm install` up to date, `python -m pytest -q` passed (110 tests). |
| 2026-12-17 | Nazha | Maruf | Class 03 Item 1 (GitHub PR teardown) updated from live `tonni19/shetu` screenshots with Lens 5 states and two embedded screenshots (`pr-42-overview.png`, `pr-35-timeline.png`), ready for review (Slide 2). Interview 3 (HR) still pending for Friday 18 Dec. |
| 2026-12-17 | Nazha | Maruf | Flag: `docs/PROJECT-STATE.md` still ends at PR #41 and calls T11 "in review", even though PRs #43 and #44 are already merged on `origin/main` (`d089922`). Left your rows untouched per `AGENTS.md`. |
| 2026-12-17 | Maruf | Tonni, Mahadi, Nazha | **The Class 03 homework is not about Shetu.** It is about the GitHub pull request page and lives in its own private repository, `SpicyFalcon619/cse3422-lab03-homework` (see its README for who does what). The Shetu-framed copy in `docs/homework/` is removed in this pull request, and the three Class 03 rows in "Requests waiting for a person" are gone. Mahadi: do not merge #50, your part is in the new repository. The Shetu project update on Sunday is a separate task.
| 2026-12-17 | Maruf | Tonni, Mahadi, Nazha | The homework repository moved into the team organization: it is now `team-anomaly-ai/cse3422-lab03-homework` (public). If your clone points at `SpicyFalcon619/...`, run `git remote set-url origin https://github.com/team-anomaly-ai/cse3422-lab03-homework.git`. The old address redirects, so nothing is lost.
| 2026-12-18 | Mahadi | Maruf, Tonni | T12 is in review (Issue #54): the cover route now calls the real `propose_cover` in the gateway (replay only) and STUB(T12) is removed from `cover_stubs.py`. Maruf: I changed the imports and header in `routes/cover.py` and removed the stand-in from your stub file, nothing else. Tonni: `CoverPanel.tsx` still says "Stand-in proposal (replay)"; it should now say something like "Recorded suggestion (replay)" (your file, not changed). A duty with no recorded answer gets 502 `replay_no_match`. |
| 2026-12-18 | Maruf | Nazha | T13: you had not started, and the Sunday update needs real rules, so Maruf moved the stand-in rules into `backend/app/rules/cover.py` and added `backend/tests/test_cover_rules.py` (R3, R4, R9, 15 cases). The header says you own the file. Please read it and the tests and tell Maruf what to change (messages, edge cases). The Selenium cover flow is still yours. `backend/app/cover_stubs.py` is deleted. Also: the Cover tab label now says "Recorded suggestion (replay)".
| 2026-12-18 | Maruf | Mahadi, Nazha, Tonni | **Live AI (T3 follow-up):** a Groq adapter is in `backend/app/ai/live.py` and `backend/app/env_file.py` reads `backend/.env`. To try it: copy `backend/.env.example` to `backend/.env`, put your own Groq key in `GROQ_API_KEY`, set `SHETU_AI_MODE=live`, restart the backend. Without a key, live mode still answers `live_not_configured`. Tests never call a real model. Mahadi: it is your module, so please read `live.py`; the model quality is not measured yet. Never commit a key.
| 2026-12-18 | Maruf | everyone | **Hosted demo:** `Dockerfile` + `render.yaml` at the repository root build the React app and serve it and the API from one address on Render (free plan, one web service, replay mode by default, SQLite reseeded on every start). Keys are typed into Render's dashboard, never committed. Public demo = synthetic data only. See `docs/DEPLOY.md`.
| 2026-12-18 | Nazha | Maruf, Tonni | T13 Selenium cover flow is in review on `feature/t13-selenium-cover` (`e2e/test_cover_flow.py`, module-scoped `e2e/conftest.py`; 6 E2E tests passing in 18.07s, 143 non-E2E passing). Two UI issues spotted (not changed here): sticky `<header class="topbar">` intercepts clicks on `.bridge-tab` after scrolling (`scroll-margin-top` would keep it clear), and `CasePage.tsx` (`replaceDuty`) can drop an update on overlapping `PATCH` requests (a functional `setLoad(prev => ...)` updater would prevent it). PR #57 separately holds the T13 rules review. |
| 2026-12-18 | Tonni | Maruf, Nazha | T14: Overview and People pages are in a pull request, plus three UI fixes: the employee chat stripe, `scroll-margin-top` on `.bridge-tab` (Nazha's sticky-header click problem) and the functional duties update in `CasePage.tsx` (Nazha's overlapping `PATCH` problem). Nazha: please rerun `e2e/` against it. No contract change. |
| 2026-12-18 | Tonni | Maruf, Nazha | Redesign step 2 (the app frame, brief item 2) is in a pull request: the crimson Congress sidebar and logo. Selenium hooks unchanged; `python -m pytest e2e` gives 6 passed on this branch. |
| 2026-12-19 | Tonni | Maruf, Nazha | Redesign step 4 (the case list, brief item 4) is in a pull request: status tabs, List and Cards views and the mini bridge. Selenium hooks unchanged (`case-card-<id>` is on the opening link in both views); `python -m pytest e2e` gives 6 passed. Maruf: see the new row in "Requests waiting for a person" (status, job title, create route). Items 2 and 3 (#73, #72) are merged. |
| 2026-12-19 | Maruf | everyone | Repository refresh (Issue #75): README, docs index and contribution guide organize the existing files. Use the docs index to find the relevant source; keep paths stable and update it when adding docs. The Render API root now has a branded status page with real database health and configuration-only AI information. Homework stays in its separate repo. |
| 2026-11-28 | Nazha | Tonni, Maruf | T9 Selenium E2E browser suite added in `e2e/` (`python -m pytest e2e -v`, 5 passing flows against live Vite + FastAPI) on `feature/selenium-e2e`. |
| 2026-12-18 | Maruf | Tonni | #70 is merged (thank you). Next: redesign every screen from the Congress build, top to bottom, as written in `docs/REDESIGN-FROM-CONGRESS.md` (also a row in "Requests waiting for a person"). Tonni's AI assistant reads that file first and works one screen per pull request, so each can be reviewed and merged quickly.
| 2026-12-18 | Tonni | Maruf | Redesign step 1 (sign-in screen, brief item 3) is in a pull request: the Congress scene and slogan. Selenium hooks unchanged. Next: the case list, the case page and the bridge, then MAP and COVER. |
| 2026-12-19 | Maruf | everyone | Issue #77: /healthz displays a branded browser page, while ordinary scripts and monitors still get JSON with the same 200/503 status. /docs uses Scalar with the existing schema; /swagger is the fallback. Keep API data shapes stable. |

## Known conflicts and open questions

- None recorded. Add a line here when two parts disagree (for example two people need different shapes for the same data), with who has to decide.
