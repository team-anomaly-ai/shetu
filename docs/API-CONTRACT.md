# Shared contract: data shapes, routes and function signatures

**Status: AGREED on 2026-11-23.** Maruf accepted this contract for the whole team that day, because the team is new to this kind of design and wanted to start building. It is the shared reference now. It is still not frozen: if a real need appears, change it by the protocol in `AGENTS.md` ("Changing a shared interface"): edit this file in your own pull request, log a handoff for everyone affected, and do not merge until they have seen it.

**The cover section (Assignment, Availability, Finding, Cover plan, Audit event, Person, the cover, audit and people routes, `propose_cover` and the cover rules) was PROPOSED on 2026-12-17 (T10, decision 35) and is NOT agreed until Tonni, Mahadi and Nazha have seen it.** Build against it only after that, and mark what you assume with `STUB(T#)`.

Why this file exists: Tonni's screens, Maruf's routes, Mahadi's gateway and Nazha's rules must fit together without waiting for each other. Everyone builds against this file. If the code and this file disagree, one of them is wrong: fix it in the same pull request and tell the people listed under "Used by".

Conventions: JSON field names are `snake_case`. Dates are ISO `YYYY-MM-DD`, ranges are inclusive. IDs are strings. Everything is synthetic data. There is **no field for the reason for leave**, and none may be added.

## 1. Data shapes

### Case
| Field | Type | Notes |
|---|---|---|
| `id` | string | |
| `employee_id`, `manager_id` | string | user IDs |
| `employee_name`, `manager_name` | string | display names, read from the users table (added 2026-11-25 at the request of Issue #28) |
| `leave_start`, `leave_end` | date | inclusive; no reason field |
| `stage` | `"map"` \| `"cover"` \| `"hold"` \| `"fit"` | `cover` added 2026-12-17 (T10, decision 35). Moves `map` to `cover` when the manager first proposes cover, `cover` to `hold` when the plan is approved. `fit` is not used yet |

### Duty
| Field | Type | Notes |
|---|---|---|
| `id` | string | |
| `case_id` | string | |
| `title` | string | short, in the employee's words |
| `evidence_type` | `"said"` \| `"documented"` \| `"suggested"` | **said** needs `quote`; **documented** needs `source_line_id`; **suggested** is only a question |
| `quote` | string or null | exact words from the employee's reply; checked by rule R1 |
| `source_line_id` | string or null | numbered line of the job description |
| `confirmation` | `"pending"` \| `"confirmed"` \| `"dismissed"` | set by a person, kept **separate** from `evidence_type` |
| `hours_per_week` | number or null | **null means unknown**; only a person fills it in, never the AI. The employee of the case or the manager sets it with `PATCH .../duties/{duty_id}` (proposed 2026-12-17) |

Rule: a `suggested` duty never counts as a fact until `confirmation` is `"confirmed"` (rule R2).

### Assignment (proposed 2026-12-17, T10)
One duty held by one colleague for a date range. The AI proposes the owner; **code sets the dates**.

| Field | Type | Notes |
|---|---|---|
| `id` | string | |
| `case_id`, `duty_id` | string | the duty must be `confirmed` |
| `cover_person_id` | string | a user id; never the employee on leave |
| `cover_person_name` | string | that person's display name (added with T14, so the Cover tab needs no call to the people list) |
| `start_date`, `end_date` | date | inclusive. A proposal covers the whole leave, so they equal `leave_start` and `leave_end`; a person may shorten them |
| `rationale` | string | one plain sentence on why this colleague, written by the AI. **Not** a reason for leave. The word `reason` is banned in data (rule 5), so this field is `rationale` |
| `status` | `"proposed"` \| `"approved"` | only the manager approves |

### Availability (proposed 2026-12-17, T10)
| Field | Type | Notes |
|---|---|---|
| `case_id`, `person_id` | string | |
| `person_name` | string | that person's display name (added with T14) |
| `spare_hours_per_week` | number | at least 0. Recorded by the manager on the colleague's behalf for now; a colleague answering for themselves comes later |
| `given_on` | date | set by the server |

### Finding (proposed 2026-12-17, T10)
The result of one rule check. Screens show every finding, passing or failing.

| Field | Type | Notes |
|---|---|---|
| `rule` | `"R3"` \| `"R4"` \| `"R9"` | |
| `ok` | boolean | |
| `message` | string | a sentence about duties and dates, for example "Monthly report has no owner from 3 December". Never a rule code alone |
| `duty_id` | string or null | the duty concerned |
| `person_id` | string or null | the colleague concerned (R4) |
| `first_uncovered_date` | date or null | R3: the first day with no owner |
| `week_start` | date or null | R4: the Monday of the week that is over capacity |

### Cover plan (proposed 2026-12-17, T10)
| Field | Type | Notes |
|---|---|---|
| `case_id` | string | |
| `assignments` | list of Assignment | |
| `availability` | list of Availability | |
| `findings` | list of Finding | R3 and R4, recomputed on every read |
| `can_approve` | boolean | true only when every finding is `ok` and there is at least one assignment |
| `approved` | boolean | |
| `mode` | `"replay"` \| `"live"` or null | how the last proposal was made; null before the first proposal |

### Audit event (proposed 2026-12-17, T10)
| Field | Type | Notes |
|---|---|---|
| `id` | string | |
| `case_id`, `actor_id` | string | |
| `actor_name` | string | |
| `action` | string | `duty_confirmed`, `duty_dismissed`, `duty_hours_set`, `cover_proposed`, `availability_recorded`, `assignment_changed`, `cover_approved` |
| `duty_id` | string or null | the duty concerned; for an assignment, its duty |
| `at` | datetime | ISO, UTC |

Never holds interview text or any reason for leave.

### Person (proposed 2026-12-17, T10)
`{"id", "name", "role", "duties_covered"}`. `duties_covered` is how many duties the person holds in approved plans. It is a count, never a score or a ranking.

### Error
`{"code": "<machine_code>", "detail": "<human sentence>"}`. Not signed in returns HTTP 401 (`not_signed_in`), a wrong user id or password 401 (`invalid_credentials`), permission problems 403 (`forbidden`), a missing case 404 (`case_not_found`), a request body of the wrong shape 422 (`invalid_request`), a failed rule 409. A cover approval that fails answers 409 `rules_failed` and adds a `findings` list (the failing Findings) next to `code` and `detail`. Other new codes (2026-12-17): 409 `nothing_to_cover` (no confirmed duty), 409 `plan_already_approved` (also for changing spare hours, a duty's hours or a duty's confirmation once the plan is approved), 404 `assignment_not_found`, 422 `unknown_person` (not a colleague), 422 `invalid_dates` (end before start, or outside the leave), 422 `no_candidates` (no colleague exists), and from `propose_cover` the gateway's own code as 502, or 503 for `live_not_configured` and `bad_mode`.

## 2. Routes (T1 and T5)

| Action | Route | Who may call it |
|---|---|---|
| Sign in | `POST /api/login` with `{"user_id", "password"}` for a seeded synthetic account (list in `backend/README.md`); the server sets a signed session cookie and returns `{"id", "name", "role"}` | anyone |
| Sign out | `POST /api/logout` (204) | anyone |
| Who am I | `GET /api/me` returns `{"id", "name", "role"}`, or 401 | a signed-in user |
| Health | `GET /healthz` defaults to JSON `{"status": "ok", "database": "ok"}` (200) or `{"status": "degraded", "database": "unreachable"}` (503); explicit HTML preference renders the same result with the same status | anyone |
| List my cases | `GET /api/cases` returns a list of case summaries (the Case fields without `duties`), only the cases this user may read: the employee's own, the manager's, every case for HR, and an empty list for a cover colleague (added 2026-11-25) | a signed-in user |
| Read a case | `GET /api/cases/{case_id}` returns the Case, including `employee_name` and `manager_name`, with a `duties` list | the employee, the manager, HR. A cover colleague gets **403** until cover assignments exist (then: only their own assignments). Anyone else gets **403** |
| Answer the interview | `POST /api/cases/{case_id}/interview/reply` with `{"turns": [{"role": "assistant"\|"employee", "text": "..."}]}`. Returns `{"mode": "replay"\|"live", "next_question": "...", "duties": [Duty], "downgraded": [title], "fact_count": n}`: `duties` is the whole Role Map as it stands (every duty of the case), `downgraded` lists the titles of "said" duties whose quote failed rule R1 (they are now "suggested"), `fact_count` is how many duties count as facts under rule R2. Quotes are checked against `employee` turns only; raw turns are **not** stored. A duty a person has confirmed or dismissed is never changed or re-added. Errors: 422 (`invalid_request`, or `bad_input` when there is no employee reply yet), 502 (the AI could not give a valid answer; the code is the gateway's: `invalid_reply`, `unknown_source_line`, `replay_no_match`, `replay_unavailable`), 503 (`live_not_configured`, `bad_mode`) (added 2026-11-26, T5) | the employee of that case |
| Confirm or dismiss a duty | `PATCH /api/cases/{case_id}/duties/{duty_id}` with `{"decision": "confirm"\|"dismiss"}`. Returns the updated Duty and writes one audit event (`duty_confirmed` or `duty_dismissed`). A person may change their mind; each change is audited. A duty that is not in this case is 404 `duty_not_found` (added 2026-11-26, T5) | the employee of that case |

**Proposed 2026-12-17 (T10): changes and new routes, not agreed yet.**

| Action | Route | Who may call it |
|---|---|---|
| Set hours on a duty (extends the confirm route) | `PATCH /api/cases/{case_id}/duties/{duty_id}` may also carry `{"hours_per_week": number}`, with or without `decision`. Writes `duty_hours_set` | the employee of that case, or its manager |
| Read the cover plan | `GET /api/cases/{case_id}/cover` returns a Cover plan | the employee, the manager, HR. A cover colleague gets 403 |
| Propose cover | `POST /api/cases/{case_id}/cover/propose` calls `propose_cover` for every confirmed duty, replaces any not-yet-approved assignments, runs the rules, writes `cover_proposed`, moves the stage to `cover`, returns the Cover plan. Nothing is approved. Errors: 409 `nothing_to_cover`, 409 `plan_already_approved`, 502 with the gateway's code | the manager of that case |
| Record availability | `PUT /api/cases/{case_id}/availability` with `{"person_id", "spare_hours_per_week"}`; returns the Cover plan; writes `availability_recorded` | the manager of that case |
| Change one assignment | `PATCH /api/cases/{case_id}/assignments/{assignment_id}` with any of `{"cover_person_id", "start_date", "end_date"}`; rules rerun; returns the Cover plan; writes `assignment_changed`. 422 if `end_date` is before `start_date` | the manager of that case |
| Approve the plan | `POST /api/cases/{case_id}/cover/approve` rechecks the stored plan. If every rule passes: marks the assignments `approved`, moves the stage to `hold`, writes `cover_approved`, returns the Cover plan. Otherwise 409 `rules_failed` with the failing findings | the manager of that case (rule R9; HR cannot approve) |
| Read the audit log | `GET /api/cases/{case_id}/audit` returns a list of Audit events, oldest first | the manager of that case, HR |
| List people | `GET /api/people` returns a list of Person | the manager, HR |

A cover colleague still gets **403** on a case. A "My duties" view for colleagues is not part of this change.

## 3. Python signatures

These let Mahadi, Nazha and Maruf write and test their parts without waiting.

```python
# backend/app/ai/gateway.py   (owner: Mahadi)  used by: routes (Maruf), tests (Nazha)
def extract_duties(turns: list[Turn], job_description_lines: list[JdLine]) -> ExtractResult:
    """Ask the model (or replay fixture) for draft duties. Always returns a validated
    ExtractResult or raises GatewayError. Never returns raw model text."""

# backend/app/rules/evidence.py   (owner: Nazha)  used by: routes (Maruf)
def check_quote(quote: str, employee_turns: list[str]) -> bool:
    """R1: True only if `quote` really appears in an employee turn, after Unicode
    normalization (so Bangla text compares correctly)."""

def counts_as_fact(duty: Duty) -> bool:
    """R2: a suggested duty counts only once a person has confirmed it."""
```

Proposed 2026-12-17 (T10). Plain dicts with the field names above, like `counts_as_fact`. No database or HTTP imports.

**Exactly what the dicts hold** (added 2026-12-17 after Nazha's review of #43; the routes build them, so the rules never see a database row):
- a duty is `{"id", "title", "confirmation", "hours_per_week"}` (`hours_per_week` is a number or `None`);
- an assignment is `{"duty_id", "cover_person_id", "start_date", "end_date"}` (dates are `date`, inclusive);
- an availability row is `{"person_id", "spare_hours_per_week"}`;
- a Finding comes back as `{"rule", "ok", "message", "duty_id", "person_id", "first_uncovered_date", "week_start"}`, with `None` for the keys that do not apply.

`check_capacity` must also return a failing R4 Finding for an assignment whose duty is not `confirmed` any more, and must not count that duty's hours.

```python
# backend/app/rules/cover.py   (owner: Nazha)  used by: cover routes (Maruf), tests (Nazha)
def check_coverage(duties: list[Duty], assignments: list[Assignment],
                   leave_start: date, leave_end: date) -> list[Finding]:
    """R3: every confirmed duty has an owner on every day of the leave. One Finding per
    confirmed duty, with `first_uncovered_date` when there is a gap."""

def check_capacity(duties: list[Duty], assignments: list[Assignment],
                   availability: list[Availability], leave_start: date, leave_end: date,
                   names: dict[str, str] | None = None) -> list[Finding]:
    """R4: for each cover person and each week (Monday to Sunday) of the leave, the sum of
    `hours_per_week` of the duties they hold that week must not exceed `spare_hours_per_week`.
    Unknown hours (null) or no availability recorded for an assigned person is a failing
    Finding that says so: unknown stays unknown, code never guesses. `names` (user id to
    display name) is optional and only makes the messages readable."""

def may_approve(user_id: str, manager_id: str) -> Finding:
    """R9: only the manager of the case approves."""

# backend/app/ai/gateway.py   (owner: Mahadi)  used by: cover routes (Maruf), tests (Nazha)
def propose_cover(duties: list[CoverDuty], candidates: list[Candidate]) -> CoverProposal:
    """Ask the model (or replay fixture) who should hold each confirmed duty. Always returns a
    validated CoverProposal or raises GatewayError. The model never sets dates or hours."""
```

| CoverDuty field | Type | Notes |
|---|---|---|
| `ref` | string | `D1`, `D2`, ...: the model refers to duties by ref, never by id |
| `title` | string | |
| `hours_per_week` | number or null | null means unknown |

| Candidate field | Type | Notes |
|---|---|---|
| `person_id` | string | a colleague (not the employee on leave) |
| `name` | string | |
| `spare_hours_per_week` | number or null | null means not asked yet |

| CoverProposal field | Type | Notes |
|---|---|---|
| `mode` | `"replay"` \| `"live"` | set by the gateway, never by the model |
| `assignments` | list of DraftAssignment | exactly one per `CoverDuty` |

| DraftAssignment field | Type | Notes |
|---|---|---|
| `duty_ref` | string | must be a ref the caller passed in |
| `cover_person_id` | string | must be a `person_id` the caller passed in |
| `rationale` | string | one plain sentence, 1 to 200 characters |

An unknown ref or person, a missing or repeated duty, or any extra field (for example a `reason`) makes the whole reply invalid (`invalid_reply`). The route, not the model, adds `id`, `case_id`, `status: "proposed"` and sets `start_date` and `end_date` to the whole leave.

### What `extract_duties` returns (added 2026-11-24, T3)

`extract_duties` returns an `ExtractResult`. Its duties are **DraftDuty**, not full Duty: the model never sets an id, a case, a confirmation or hours. The route (T5) turns each DraftDuty into a Duty by adding `id`, `case_id` and `confirmation: "pending"`, and sets `hours_per_week: null`.

| ExtractResult field | Type | Notes |
|---|---|---|
| `mode` | `"replay"` \| `"live"` | set by the gateway, never by the model; show it in a demo so a replay is never called live |
| `next_question` | string | one follow-up question, in the language the employee used |
| `duties` | list of DraftDuty | may be empty |

| DraftDuty field | Type | Notes |
|---|---|---|
| `title` | string | 1 to 120 characters |
| `evidence_type` | `"said"` \| `"documented"` \| `"suggested"` | same meaning as in Duty |
| `quote` | string or null | required for `said`; must be null otherwise. Still checked by rule R1 |
| `source_line_id` | string or null | required for `documented` and must be an id the caller passed in; must be null otherwise |

A `suggested` DraftDuty carries neither a quote nor a source line: it is only a question. Extra fields in the model's reply (for example a "reason") make the whole reply invalid.

`GatewayError` has the same two fields as the Error shape: `code` and `detail`. Codes: `bad_input`, `invalid_reply`, `unknown_source_line`, `replay_no_match`, `replay_unavailable`, `live_not_configured`, `bad_mode`. A route should turn it into an error response and never show model text.

## 4. Who depends on what

| If this changes | Tell | Because |
|---|---|---|
| A Duty or Case field | everyone | all four parts read it |
| A route or its response | Tonni, Maruf | the screens call it |
| `extract_duties` or `ExtractResult` | Maruf, Nazha | routes call it, tests replay it |
| `check_quote` or `counts_as_fact` | Maruf, Mahadi | routes call them, the gateway output feeds them |
| `stage` values, Assignment, Availability, Finding, Cover plan, Audit event, Person | everyone | the screens, routes, rules and gateway all read them (proposed 2026-12-17) |
| `propose_cover` or `CoverProposal` | Maruf, Nazha | the cover route calls it, tests replay it |
| `check_coverage`, `check_capacity`, `may_approve` | Maruf, Tonni | the cover route calls them; the rules list on the Cover tab shows their Findings |

Add a row to the Handoff log in `docs/TEAM-BOARD.md` whenever you change something in this table.
