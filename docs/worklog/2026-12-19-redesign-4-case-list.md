# Redesign 4: the case list becomes the Congress leaves page

- Author: Sadia Noman Tonni
- Branch: feature/redesign-case-list
- Date: 2026-12-19

## What I did
Item 4 of `docs/REDESIGN-FROM-CONGRESS.md`. The first page after sign-in now works like the Congress leaves page:
- Status tabs with counts (All, Planning, Cover approved, Returning) filter the list.
- A List and Cards switch. The list has a shaded header and the columns Employee, Status, Leave dates, Current stage and Manager. The cards are tinted by status and the whole card opens the case.
- "Current stage" shows the stage name and when it happens, with the small bridge (arch over a deck with four piers) that Congress draws in its rows. The crimson part of the arch grows as the case moves from Map to Fit.
- On a phone each row becomes a stacked card and the view switch fills the width.

## Congress source
`apps/web/src/app/(workspace)/leaves/page.tsx`, `components/leaves-table.tsx`, `components/leave-status.tsx`, `components/stage-dots.tsx` and `MiniBridge` in `components/leave/bridge.tsx` (`team-anomaly-ai/shetu-congress`). Rebuilt as `CaseListPage.tsx`, `StageDots.tsx` (now the mini bridge), `stages.ts` (`statusFor`, `STATUS_LABEL`), `Icon.tsx` (five Lucide shapes added) and plain CSS.

## How it works
Layout and filtering only; no API, route or contract change. The server still decides which cases are sent; the tabs only filter what arrived. The status is derived from the case's `stage` (Map and Cover are Planning, Hold is Cover approved (approval may occur before leave begins), Fit is Returning), so no status is invented. Week and day counts are computed by code. The Selenium hooks `case-card-<id>`, `cases-empty` and `case-list` are kept; `case-card-<id>` is on the link that opens a case in both views. New hooks: `filter-<status>`, `view-list`, `view-cards`, `cases-filter-empty`.

## How I tested it
`npm run typecheck` and `npm run build` pass. `python -m pytest e2e -q`: 6 passed. In Chrome as the manager at 1360 px and 390 px, in both views: no sideways scrolling.

## Not finished / known problems
Left out because our API has nothing behind them (a request for Maruf is on the board):
- The "Closed" status and tab. A case has only a `stage`, so a finished leave cannot be told apart.
- The job title under each name.
- The "New leave" button (no create route).
- Congress keeps a stored status; ours reflects workflow progress. Cover approved does not imply the leave has started.
- No stubs.
