# Redesign every screen from the Congress build

**For:** Tonni's AI assistant (frontend, board row T14). Other assistants: read it so you know what the screens are about to do, and do not edit `frontend/`.
**Decision:** 35 in `docs/DECISIONS.md` (the screens are rebuilt from the Congress build's layout, not only its look), and 34 (plain CSS, no Tailwind, shadcn or Next.js).
**Written:** 2026-12-18 by Maruf, with an AI assistant.

## The job

The Congress build is much closer to a finished product than our screens. Go through our screens **from top to bottom** and make each one **work and look exactly like its Congress screen**: the same layout, the same order of things on the page, the same states (empty, loading, error, locked), the same wording where the wording is right for us. Keep our stack and our API.

"Exactly" means the user sees the same screen. It does **not** mean copying the code: the Congress build is Next.js with Tailwind and shadcn; ours is React with Vite and plain CSS. Rebuild each screen in our files.

## Where the Congress build is

- Repository: <https://github.com/team-anomaly-ai/shetu-congress> (public). Clone it **outside** this repository, in its own folder. Do not copy it in.
- Live app to look at while you work: <https://shetu-congress.vercel.app>
- Read first in that repository: `DESIGN.md` (colours, type, spacing), `PRODUCT.md`, and `apps/web/AGENTS.md`.
- The screens are in `apps/web/src/app/` and the pieces in `apps/web/src/components/` and `apps/web/src/components/leave/`.

## Which Congress screen becomes which of ours

Work in this order. It is the order a person sees the app.

| # | Congress source (`apps/web/src/...`) | Our file (`frontend/src/...`) | Notes |
|---|---|---|---|
| 1 | `app/globals.css`, `components/ui/*`, `components/shared.tsx` | `styles.css`, `components/ui.tsx`, `components/Icon.tsx` | The shared look first: tokens, buttons, badges, cards, tables, avatars, empty and loading states. Everything below uses it. |
| 2 | `app/(workspace)/layout.tsx`, `components/app-sidebar.tsx`, `account-switcher.tsx`, `server-status.tsx` | `components/AppShell.tsx` | The frame: sidebar, top bar, who is signed in, the server status. |
| 3 | `app/sign-in/page.tsx`, `components/sign-in-scene.tsx` | `pages/SignInPage.tsx` | Keep the demo-account buttons our Selenium tests click. |
| 4 | `app/(workspace)/leaves/page.tsx`, `components/leaves-table.tsx`, `leave-status.tsx`, `stage-dots.tsx` | `pages/CaseListPage.tsx`, `components/StageDots.tsx` | The list of leave cases. |
| 5 | `app/(workspace)/leaves/[id]/page.tsx`, `components/leave/leave-view.tsx`, `bridge.tsx` | `pages/CasePage.tsx`, `components/Bridge.tsx` | The case page frame and the four-stage bridge. |
| 6 | `components/leave/map-stage.tsx`, `duty-choice.tsx`, `ask-handover.tsx` | `components/InterviewPanel.tsx`, `DutyCard.tsx`, `DutyControls.tsx` | MAP: the interview, the duties and their evidence. |
| 7 | `components/leave/cover-stage.tsx`, `rules-inspector.tsx`, `cover-report.tsx` | `components/CoverPanel.tsx` | COVER: the plan, the rules, the approval, the spare hours. |
| 8 | `components/leave/during-stage.tsx`, `while-away.tsx`, `change-card.tsx`, `outbox.tsx` | the HOLD stage in `pages/CasePage.tsx` | Only what our API can already do (see "Do not invent routes"). |
| 9 | `components/leave/return-stage.tsx`, `return-fit.tsx`, `return-guard.tsx`, `return-item.tsx` | the FIT stage in `pages/CasePage.tsx` | Same limit as 8. |
| 10 | `app/(workspace)/page.tsx`, `components/overview-metrics.tsx`, `leave-calendar.tsx`, `lib/overview.ts` | `pages/OverviewPage.tsx` | Tonni's page from #70 is the starting point. The leave calendar is the part not built yet. |
| 11 | `app/(workspace)/people/page.tsx` | `pages/PeoplePage.tsx` | Starting point is #70. |
| 12 | `app/(workspace)/audit/page.tsx` | `components/AuditPanel.tsx` | Ours is a panel inside the case; match the look of the Congress log. |

Congress screens with **no** counterpart in our API: `leaves/new`, `compliance`, `cover/[token]`, `docs`, `tour`. Do not build them unless Maruf says a route exists (below).

## How to work

1. Run both apps side by side: ours (`start-shetu.bat`, or the backend plus `npm run dev` in `frontend/`) and Congress (live link above). Compare the same screen in the same state, as the same kind of user.
2. **One screen per pull request**, in the order of the table. Small pull requests are reviewed and merged quickly; a half-finished redesign must never sit on `main`. Every pull request leaves the whole app working.
3. Name the Congress source file in the worklog of each pull request (decision 35 requires it) and in the file header's `AI NOTE`.
4. After each screen, update the screen's row in `docs/TEAM-BOARD.md` (T14) and add a line to the Handoff log. Follow `AGENTS.md`, "Shared files, and how to edit them".
5. Sunday 20 December is the demo. Do items 1 to 7 first (the shell, sign-in, the list, the case page, MAP, COVER). Those are what the update shows. Items 8 to 12 come after, in order, only if time allows.

## What must not change

- **Our API and the contract.** The screens draw what `docs/API-CONTRACT.md` returns. No new field, route or data shape in a redesign pull request. If a Congress screen shows something our API cannot supply, **do not invent it and do not fake it**: leave it out, write it under "Not finished" in the worklog, and add a row in "Requests waiting for a person" for Maruf (T11 owns the routes).
- **The Selenium hooks.** Nazha's tests click and read `data-testid` values (`demo-<userId>`, `sign-in-submit`, `case-page`, `case-card-<id>`, `duty-<id>`, `sign-out`, and the ones in `frontend/README.md`, `e2e/`). Keep every one, on the same kind of element. Before you open a pull request, run `python -m pytest e2e -v` from the repository root (6 tests, about two minutes). If a hook has to move, change the test in the same pull request and tell Nazha.
- **The product rules in `AGENTS.md`.** Especially: no reason for leave anywhere (rule 5); no score, rank, bar or ranking of a person (rules 6 and 12); the AI proposes and a person decides, so an AI proposal must look like a proposal and never like a fact (rules 1 and 2); permissions are the server's job, so a hidden button is not security (rule 9).
- **Gender-neutral wording** (rule 11). The Congress build may say "she" or "her". Write "the employee" or "they" in our screens.
- **The stack.** No Tailwind, shadcn, Next.js, or new dependency (decisions 32 and 34). Plain CSS in `styles.css`, Lucide shapes copied into `Icon.tsx`, the font as decision 34 says.
- **No decorative emoji** anywhere on a screen. Use icons, numbers, or nothing.

## Definition of done for one screen

- It looks and behaves like the Congress screen in the same state: loaded, empty, loading, error, locked, and the 401, 403 and 404 cases our `StatusPanel` already handles.
- `npm run typecheck` and `npm run build` pass; the e2e suite passes; the backend tests still pass.
- You opened it in Chrome as an employee, a manager and HR, and checked the screen at a narrow width too.
- Worklog and AI-USAGE row written; the board row and Handoff log updated.
