# Update 2 plan: a working backend and frontend for the project update

Written 17 December 2026. The next lab is a project update where every member shows their part, so we need a working backend and a working frontend, with the Congress screens in this app. The date of the update is not known yet; the plan is in steps so it can be cut at any point. Everything here is a proposal until the team agrees (see "To decide").

## What we show

A demo that runs from sign-in to an approved cover plan, on synthetic data:

1. Sign in as the manager. The **overview** shows what needs attention.
2. Sign in as the employee. In the **Map** tab, answer the interview, see the Role Map with evidence, confirm or remove duties.
3. Sign in as the manager. In the **Cover** tab, propose cover, see why each duty went to that colleague, the load bars and the rules list. Leave one day uncovered: approval stays disabled and says which duty and date. Fix it and approve.
4. The **audit log** shows every step with who and when.

Not in this update (shown honestly as "next"): the Hold tab, the Fit tab, rules R5 to R8, and the return explanation. People and the leave calendar are extras if time allows.

## To decide (Maruf, then the team)

| Question | Default in this plan | What it costs |
|---|---|---|
| The screens come from Congress, not only the look. Decision 24 said "ideas only" | Rebuild each Congress screen in our React and plain CSS, from the Congress layout. No Tailwind, shadcn or Next.js. Name the source in each worklog | A new decision (35) that revises 24, and a credit line in the worklog |
| Three stage tabs (Map, Hold, Fit) or four (Map, Cover, Hold, Fit) | Four. Cover has its own approval and rules, as in Congress | A new stage value `cover` in the contract and the types, a fourth pier for Tonni, and the deck and planning docs that say three stages need a note |
| Cover proposals: manager form or AI | The AI proposes in replay mode, the rules check, the manager approves, as in Congress | One new gateway task for Mahadi |

## Who does what

| ID | Owner | Work | Needs | Ready when |
|---|---|---|---|---|
| T10 | Maruf | Decision 35 and the contract for cover: tables for assignments and availability, routes below, the `cover` stage | the three decisions above | the contract is merged |
| T11 | Maruf | Cover, availability, audit and people routes, the seed data and tests | T10, T12 (stubbed until merged), T13 (stubbed until merged) | routes merged |
| T12 | Mahadi | `propose_cover` gateway task: schema, prompt, replay replies for the three synthetic cases, tests | the Assignment shape in T10 | merged |
| T13 | Nazha | Rules R3 (coverage by date), R4 (weekly capacity) and R9 (only the manager approves) as plain functions with tests. Then a Selenium flow for the cover plan | the Assignment and Availability shapes in T10 | merged |
| T14 | Tonni | T6 first (interview and Role Map with Confirm and Remove). Then the overview, the Cover tab (table, load bars, rules list, approve), the audit log. Port from the Congress files named below | T5 (merged), then T11 | each screen merged |

Order: T10 first, on its own, because everyone depends on its shapes. T12, T13 and T11 can then run at the same time. Tonni starts T6 now: it needs nothing new.

Congress files to read for each screen (repository `shetu-congress`, folder `apps/web/src`): overview `app/(workspace)/page.tsx` and `lib/overview.ts`; the leave page `components/leave/leave-view.tsx` and `bridge.tsx`; the Map tab `map-stage.tsx`; the Cover tab `cover-stage.tsx` and `rules-inspector.tsx`; audit `app/(workspace)/audit/page.tsx`.

## Proposed contract (not agreed)

All dates are ISO text, both ends inclusive.

| Shape | Fields |
|---|---|
| Assignment | `id`, `case_id`, `duty_id`, `cover_person_id`, `start_date`, `end_date`, `rationale` (plain words, from the AI), `status` (`proposed` or `approved`) |
| Availability | `case_id`, `person_id`, `spare_hours_per_week`, `given_on` |
| Finding | `rule` (`R3`, `R4`, `R9`), `ok`, `message`, `duty_id` and `first_uncovered_date` when relevant |
| Cover plan | `assignments`, `availability`, `findings`, `can_approve` |

| Route | Who | What it does |
|---|---|---|
| `GET /api/cases/{id}/cover` | employee, manager, HR | the Cover plan above |
| `POST /api/cases/{id}/cover/propose` | manager | the AI proposes an owner and dates for each confirmed duty; rules run; nothing is approved |
| `PUT /api/cases/{id}/availability` | manager | records a colleague's spare hours per week |
| `PATCH /api/cases/{id}/assignments/{assignment_id}` | manager | changes the owner or dates of one proposed assignment; rules rerun |
| `POST /api/cases/{id}/cover/approve` | manager | approves; answers **409** with the failing findings if any rule fails |
| `GET /api/cases/{id}/audit` | manager, HR | every proposal, answer and approval, with who and when |
| `GET /api/people` | manager, HR | people with the number of duties they cover; never a score |

Cover colleagues keep getting 403 on a case for now. A "My duties" view for them is not in this update.

## Risks

- Tonni is a beginner and the frontend is the long part. The plan keeps the first slice small (T6, overview, Cover, audit) and she and the AI assistant port one Congress file at a time.
- Rules R3 and R4 are Nazha's. If they are late, T11 uses a labelled `STUB(T13)` and the demo says so.
- No live model: every AI answer in the demo is a replay and must be called one.
- The `cover` stage touches three people's code. Decide it before T10, not after.

## Step order, so it can be cut anywhere

1. Decisions and T10 (the contract). 2. T6 plus T12, T13 and T11 in parallel. 3. The overview and the Cover tab. 4. The audit log. 5. Extras: People, the leave calendar. 6. Later: Hold, Fit, R5 to R8.
