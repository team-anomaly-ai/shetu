# Class 03 homework (Item 1): live GitHub pull request teardown

- Author: Nazha Tarannum Roza
- Branch: feature/class-03-nazha
- Date: 2026-12-17

## What I did
Checked `docs/homework/class-03/1-teardown-github-pull-request.md` against the live `tonni19/shetu` GitHub interface across six views (empty open PR list, closed PR list, merged PR `#35` overview/timeline/merged box/`Files changed`, closed PR `#42`, and `/pull/999999`). Fixed inaccurate labels (10 repo tabs instead of 6, `Review requests`, `Submit review`, exact empty-state wording, `Owner`/`Collaborator` badges, `Copilot` appearing under `Reviewers` in `#42` vs absent in `#35`), added Lens 5 states and stale-review dismissal takeaways, and attached two screenshots (`pr-42-overview.png` and `pr-35-timeline.png`).

## Why
Class 03 homework Item 1 requires verifying the draft teardown against live GitHub screens and attaching one or two screenshots before the Saturday 19 December merge cutoff for the Sunday 20 December presentation (Slide 2).

## How it works
Documentation and screenshots only; no backend or frontend code changed. Also refreshed my local setup (`requirements-dev.txt`, `python -m app.seed`, `npm install`) after pulling `main` through `d089922`.

## How I tested it
- Refreshed local environment and ran `python -m pytest -q` from the repo root: **110 passed in 12.19s**.
- Visually checked both attached screenshots to confirm no secrets, emails, or real employee data appear.

## Not finished / known problems
- **Loading state (Lens 5):** not caught in the static screenshots taken on 17 December; marked honestly in the table.
- **Open blocked merge box:** no open pull request existed (`Open 0`), so the blocked state cites `#42` (`Review required` in the list) and `#35`'s stale-review dismissal rather than an active open merge box.
- **Interview 3 (HR / leave admin):** pending for Friday 18 December on a separate short-lived PR.
- **State drift flagged for Maruf:** `docs/PROJECT-STATE.md` still ends at PR #41 and calls T11 "in review", although PRs #43 and #44 are already merged on `origin/main` (`d089922`).

## AI assistance
Gemini helped structure the live audit checklist, rewrite `1-teardown-github-pull-request.md` directly from my live screenshots, and draft this worklog note and the `AI-USAGE.md` row. I captured all live GitHub screenshots myself, refreshed and tested my local setup, and reviewed the document for accuracy and honest wording.
