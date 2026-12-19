# Project State

The current picture of the project. Keep it short: this is "where are we now", not history. History lives in `docs/worklog/` and in GitHub's pull request list.

**Update this file whenever the state of the project changes, not only when code changes.** The triggers and the routine are in `AGENTS.md`, section "Keep the project state current". If this file looks old, assume it is wrong and check GitHub.

Last updated: 2026-12-19. PR #74 (case list redesign) and #76 (repository and API root status refresh) are merged. Issue #77 adds the browser health page, Scalar reference and consistent favicon across browser entry points.

## Milestones

| Checkpoint | Goal | Status |
|---|---|---|
| Proposal, 15 Nov 2026 | Pitch | **Done.** Presented on 15 November; the deck (`05-Shetu-Proposal-Deck.pptx`) was submitted to the portal on 14 November. Feedback, asked in both places we presented: *why only for mothers, when anyone could use it? Where is the niche? Isn't it just a work planner?* The instructor also mentioned tokenization and vectorization (embeddings). Our answers are not agreed yet (see Next up). Not recorded here: whether the Excel sheet was entered in the faculty's Google Sheet |
| Progress, 26 Nov 2026 (online) | Show about 10 to 15%: GitHub set up, every member present, group discussion of the features | **Done.** Online presentation on 26 November; all four members attended. |
| Update 1 (30%) | MAP works: interview, Role Map, a forgotten duty found, initial cover check | Implementation working; checkpoint date unconfirmed |
| Update 2 (60%) | HOLD works: a change typed in plain words is understood and re-planned | Not started |
| Final (100%) | All three stages, tests green, AI measured | Not started |

## What works now

The hosted demo uses synthetic data only. The Sunday update is approximately halfway through the planned product.

| Area | Current implementation |
|---|---|
| Backend (T1, T5, T11) | Sign-in, server-side permissions, cases, interview, duty confirmation and hours, cover plan and assignment routes, approval, audit and people |
| AI gateway (T3, T8, T12) | Three synthetic replay scenarios; optional live Groq interview. Cover proposals are replay only. Model accuracy is still unmeasured |
| Rules (T4, T13) | R1 exact evidence, R2 confirmation, R3 cover dates, R4 weekly capacity, R9 manager approval |
| Frontend (T2, T6, T14) | Sign-in, Overview, People, case list, four-stage bridge, Map, Cover, audit. Congress-style shell, sign-in and case list merged in #72–#74 |
| Quality (T9, T13) | Backend and evaluation tests in CI; six local Selenium browser flows. Frontend checks run separately |
| Hosting | [Vercel app](https://shetu-lab.vercel.app), [Render API](https://shetu-jgiv.onrender.com), Neon PostgreSQL; SQLite for local/test |
| Learning guide | [GitHub Pages](https://team-anomaly-ai.github.io/shetu/) and [local guide](learn/index.html) |

The cover contract is still proposed (decision 35). Hold and Fit, the leave calendar, the colleague duty view, rules R5–R8 and model accuracy evaluation are unfinished. The branded API status page is merged (#76). Issue #77 adds browser health and Scalar documentation while preserving JSON monitoring and Swagger UI.

## In progress

| Board row | What | Who | Where |
|---|---|---|---|
| T14 | Overview and People merged (#70); shell and sign-in redesigns merged (#73, #72); case list redesign merged (#74). Case page next; leave calendar pending. | Tonni | Redesign brief |
| Sunday update | Outline of who shows what, the click-through order and what is not done | Maruf (each member checks their own row) | PR #67, merged |
| Cover contract | Decision 35 and `docs/API-CONTRACT.md` are still **not confirmed** by Tonni, Mahadi and Nazha | Tonni, Mahadi, Nazha | asked in a comment on PR #67 |

## Next up

1. Verify the live demo and local backup with the full team before the 20 December project update. Follow [Sunday update outline](SUNDAY-UPDATE-OUTLINE.md).
2. Complete the case page, Map and Cover screen redesigns in the order of the [redesign brief](REDESIGN-FROM-CONGRESS.md).
3. Confirm the cover contract with all affected owners and address remaining review points.
4. Build Hold and Fit, evaluate model quality and complete the remaining rules according to the checkpoint plan.
5. Stretch features remain after the core flow. The Class 03 homework is tracked in [its own repository](https://github.com/team-anomaly-ai/cse3422-lab03-homework).

## Known problems and open questions

- Hosted AI provider: Groq (`qwen/qwen3.8-27b`) is used for the interview in live mode, as in Shetu Congress. A bake-off between models is not done.
- The faculty's later checkpoint dates (Update 1 at 30%, Update 2) are unknown. Maruf confirmed that Thursday 26 November is the final date for the 10 to 15% presentation; an earlier note about Sunday 29 November is dropped.
- A separate, public **Congress** build of Shetu exists (`SpicyFalcon619/shetu-congress`, Next.js and PostgreSQL, made by Maruf and Tonni for the AI Builders Congress 2026; its team page also lists Rowshonur Rahman Rizvy, who is not on the lab team, so credit him when adapting ideas). Our proposal answers called the earlier work "a one-case prototype". The team has to decide how to tell the instructor. This lab project stays a new build here, and anything adapted from Congress is credited in the worklog.
- The repository itself is **public** (checked on GitHub on 17 December 2026; it was written down as private before, and nobody has recorded when it changed). So everything in it can be read by anyone: never commit names with student IDs, emails, keys, course PDFs, or anything that identifies a person we interviewed. The learning guide on GitHub Pages publishes only `docs/learn`. Never put names with student IDs, emails, keys or course PDFs in `docs/learn`.
- Member roles are **confirmed** (all four accepted on 23 November 2026, reported by Maruf): Tonni frontend and UI/UX, Maruf full stack, Mahadi AI, Nazha rules and quality. Details: `docs/TEAM-BOARD.md`. `CONTRIBUTIONS.md` is not created yet; add it when the first work lands.
- Who holds the Groq key: it is in Maruf's Render settings and his local `backend/.env` only.
- Task tracking: GitHub Issues with a Projects board is proposed instead of Jira. Not decided.
- No review is recorded on pull requests #4 to #15 (merged before `main` was protected). From now on every pull request needs an approval from another member.

## Team and access

The repository moved on 18 December 2026 to the organization: **`team-anomaly-ai/shetu`** (the old `tonni19/shetu` address redirects). All four members have access: `tonni19`, `SpicyFalcon619` (organization admin), `NazhaTarannum` and `HasanGMS0047` (write). Anyone with write access can review and merge a pull request, but **not their own**, and must use **their own GitHub account** so the history shows who reviewed what. Merge type: **merge commit**, not squash, so each member's own commits stay visible. **Exception to fix:** #58, #64, #65, #66 and #68 were squash merged by mistake of habit; their commits are one commit each on `main`. Use merge commit from now on.

**`main` is protected** (since 16 November 2026, when `tonni19`'s GitHub Pro became active): no direct pushes, no force pushes, and every pull request needs **one approving review from a member who is not the author** before it can be merged. This also applies to the owner. **Learning guide online:** https://tonni19.github.io/shetu/ (published by `.github/workflows/learn-guide.yml` whenever `docs/learn` changes on `main`; the workflow publishes only that folder. First published on 16 November 2026 and checked live).

Three of the accounts (`SpicyFalcon619`, `tonni19`, `NazhaTarannum`) are signed in on Maruf's computer. At the team's request, some pull requests were pushed or merged from it under one of them. The worklog notes and the table below say which. Commits are authored under the name of the person who wrote them.

## Merged so far

This list lags by one: the pull request that updates this file cannot list itself, so the next update records it.

| PR | What | Author | Merged by |
|---|---|---|---|
| #2 | Removed an out-of-date line from this file (Issue #1) | HasanGMS0047 | SpicyFalcon619 (approved and merged) |
| #4 | Project state, decisions 14 and 15, worklog (Issue #3) | SpicyFalcon619 | tonni19. No review recorded |
| #6 | Voice input is a stretch feature everywhere; slides rebuilt; decision 16 (Issue #5) | SpicyFalcon619 | tonni19. No review recorded |
| #8 | Refreshed this file and added the rule that keeps it current; decision 17 (Issue #7) | tonni19 (commits by Ahmad Maruf Hossain) | SpicyFalcon619. No review recorded |
| #9 | Recorded that the instructor email was sent | SpicyFalcon619 | tonni19. No review recorded |
| #10 | Interactive learning guide; decision 18 | tonni19 (commits by Ahmad Maruf Hossain) | SpicyFalcon619. No review recorded |
| #12 | Workbook tidied, shorter elevator pitch, deck change proposals (Issue #11) | HasanGMS0047 | NazhaTarannum. No review recorded |
| #13 | Final elevator speech in the workbook, pitch pack and slide notes; speaker split; decisions 20 and 21 | NazhaTarannum (commits by Ahmad Maruf Hossain) | SpicyFalcon619. No review recorded |
| #14 | Speaker scripts for all ten slides (`docs/planning/07-Speaker-Scripts.md`); decision 22 | tonni19 (commits by Ahmad Maruf Hossain) | NazhaTarannum. No review recorded |
| #15 | Project state brought up to date after #14 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19. No review recorded |
| #16 | Learning guide online with GitHub Pages; six "Deeper, in plain words" lessons; presentation feedback; decision 23 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, **approved by tonni19** (the first reviewed pull request under branch protection) |
| #17 | Project state after #16 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #18 | Plan for the 26 November progress presentation; decision 24 (ideas, not stacks, from Congress) | NazhaTarannum (commits by Ahmad Maruf Hossain) | SpicyFalcon619, approved by SpicyFalcon619 |
| #19 | Project state after #18, wording tidy-ups | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19 |
| #20 | Team board, shared contract, coordination rules, positioning answers; decisions 25 to 28 | NazhaTarannum (commits by Ahmad Maruf Hossain) | SpicyFalcon619, approved by SpicyFalcon619 |
| #21 | Evidence rules R1 and R2, pytest and CI (T4) | NazhaTarannum | tonni19, approved by tonni19 |
| #23 | Backend skeleton (T1), joined with T4, conflict guards and the new rules in `AGENTS.md`; decisions 29 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 (earlier approvals were dismissed by GitHub because the merge-base changed; see the worklog) |
| #24 | Three synthetic cases with answer keys (T7) | NazhaTarannum | SpicyFalcon619 |
| #25 | AI gateway with a replay adapter, first prompt and one Banglish fixture (T3; Issue #22) | HasanGMS0047 | SpicyFalcon619 |
| #26 | State after #21 and #23, requests table, `GEMINI.md` and Copilot pointer files; decision 30 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #27 | R1 and R2 explanation in the author's own words | NazhaTarannum | SpicyFalcon619 |
| #29 | Display names on a case and the case list route (T1 follow-up) | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19 |
| #31 | Frontend skeleton: sign-in, case list and case page (T2; Issue #28); decision 32 | tonni19 | SpicyFalcon619, approved by SpicyFalcon619 |
| #32 | Interview route and confirm or dismiss route (T5), replay mode | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19 |
| #33 | Refresh-your-setup-after-pulling rule and a request for every member; decision 33 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19 |
| #34 | Rule R1: ignore case and require 3 words (T4) | NazhaTarannum | SpicyFalcon619 |
| #35 | Selenium end-to-end browser tests (T9) | NazhaTarannum | SpicyFalcon619 |
| #36 | Frontend restyle in the Congress look (T2); decision 34 | tonni19 | SpicyFalcon619 |
| #37 | Project state after pull requests 32 to 36 | SpicyFalcon619 | tonni19, approved by tonni19 |
| #38 | Fix the sign-in form cut off at the top on short windows (T2) | tonni19 | SpicyFalcon619, approved by SpicyFalcon619 |
| #39 | Replay fixtures for the three synthetic cases and a gateway check (T8; Issue #30) | HasanGMS0047 | SpicyFalcon619, approved by SpicyFalcon619 |
| #40 | Class 03 homework: teardown, interviews, canvas, screens, payments, split four ways | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #41 | Update 2 plan, proposed cover contract (T10), decision 35 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19. The other three members have not yet confirmed the contract |
| #43 | Cover plan routes with labelled stand-in rules (T11) | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19. Nazha's review came after the merge |
| #44 | Plan the Sunday 20 December presentation and record the deadline | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #45 | Class 03 item 1: live GitHub pull request teardown and screenshots | NazhaTarannum (one wording fix pushed by Maruf on her branch) | tonni19, approved by tonni19 |
| #46 | Fix the review points on the cover routes; project state | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by NazhaTarannum and tonni19 |
| #47 | Interview, Cover tab and audit log screens with a four-stage bridge (T6, T14 in part) | SpicyFalcon619 (commits by Ahmad Maruf Hossain, Tonni co-author) | tonni19, approved by tonni19 |
| #48 | Privacy rule for interview notes: the repository is public | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #51, #52, #53 | The Class 03 homework moved out; a pointer to its own repository in `AGENTS.md` and this file | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #55 | T12 `propose_cover` in the gateway (replay) | HasanGMS0047 | SpicyFalcon619, approved by SpicyFalcon619 |
| #56 | T13 rules R3, R4, R9 in `backend/app/rules/cover.py` with unit tests | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #57 | T13 review: dedupe duty hours per week in R4, edge-case tests | NazhaTarannum | SpicyFalcon619, approved by SpicyFalcon619 |
| #58 | T13 Selenium cover flow; Windows fixes (two commits by Maruf on her branch) | NazhaTarannum | SpicyFalcon619, approved by SpicyFalcon619. Squash merged |
| #59, #60, #61, #62 | Live AI: Groq adapter and `.env` reader; User-Agent fix; default model `qwen/qwen3.8-27b` and `<think>` removal; "Live AI" note in the interview | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #63 | Hosting: the API serves the built app; `Dockerfile`, `render.yaml` | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | tonni19, approved by tonni19 |
| #64 | Hosting like Congress: Neon (Postgres) support and Vercel config; decision 36 | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | SpicyFalcon619, approved by tonni19. Squash merged |
| #65 | Fix the demo seed on Postgres (foreign-key order) | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | SpicyFalcon619, approved by tonni19. Squash merged |
| #66 | README: live links, status, run locally | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | SpicyFalcon619, approved by tonni19. Squash merged |
| #68 | The API shows a status page at its root; the app is only on Vercel | SpicyFalcon619 (commits by Ahmad Maruf Hossain) | SpicyFalcon619, approved by tonni19. Squash merged |

## Things every assistant should know right now

- **The Class 03 homework is a different repository.** It is about the GitHub pull request page, not Shetu, and lives in `team-anomaly-ai/cse3422-lab03-homework` (all four members have access). Do not add homework files here. The Sunday 20 December project update is separate and stays in this repository.
- **Project layout.** Import the backend as `app...`, never `backend.app...`; tests run from the repo root or `backend/`; every source file has the standard header; check open pull requests before creating files. `AGENTS.md`: "Project layout and names" and "Avoiding conflicts". A guard test (`backend/tests/test_conventions.py`) and `.github/CODEOWNERS` back this up.
- **Positioning (working answer, decision 28).** Shetu is role-continuity software, not a generic work manager: it manages a role through one absence and its return. Do not build task boards, time tracking, productivity scoring or auto-assignment (`AGENTS.md` rule 12). Wording is gender-neutral (rule 11). Details: `docs/planning/08-Positioning-and-Strategy.md`.
- **Coordinate before you act.** Read `docs/TEAM-BOARD.md` and `docs/API-CONTRACT.md` at the start of every session, check on `origin/main` that the parts you depend on are really merged, and use labelled stubs (`STUB(T#)`) rather than guessing or building someone else's part. The rules are in `AGENTS.md`, section "Coordinate before you act".
- Merged code: the backend (T1), evidence rules (T4), synthetic cases (T7), the AI gateway (T3, T8, T12), the interview, confirm and cover routes (T5, T11), rules R1 to R4 and R9, the Selenium tests (T9, T13) and the frontend (T2, T6, T14 in part). **The interview can use a live Groq model; the cover proposal is a labelled replay, and replay is the default.** Do not assume any other file or function is there; check `origin/main` and `docs/TEAM-BOARD.md`.
- Voice input is a **stretch** feature (decision 16), not cut and not in the first version.
- Speaker scripts exist for all ten slides (decision 22). **Tonni's parts (the elevator speech, slides 2 and 3) are exactly as she wrote them: never edit or "improve" them.** The scripts for slides 4 to 10 are drafts that Mahadi, Maruf and Nazha edit into their own words, so those may change.
- The deck wording fixes 1 to 5 are applied (decision 19). The bank statistic is a net fall in the count, never "women who left".
- `main` is protected: a pull request cannot be merged without an approving review from another member. Do not try to bypass it.
- Do not push, pull, merge or open issues or pull requests unless the member asks, and ask which GitHub account to use each time.
