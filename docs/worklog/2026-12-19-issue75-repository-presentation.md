# Issue 75 — repository and API presentation refresh

- Author: Ahmad Maruf Hossain
- Branch: feature/75-repository-presentation
- Date: 2026-12-19

## What I did

Rebuilt the root README around the lab branding, actual screenshots, current stages, architecture and demo. Added a documentation index and contribution guide; refreshed the current-state summary, team board and agent pointers. Existing planning, contract and worklog paths are preserved. Replaced the static API-root page with a branded status view.

## How it works

The API root uses the existing health function to check the database. Its response shows status, process uptime, version and the configured interview AI mode, plus a separate replay label for cover proposals. The JSON /healthz route stays unchanged. No provider call, secret or database connection detail is exposed.

Visual reference: Shetu Congress README and apps/api/src/shetu_api/status_page.py. Credit the Congress team (Maruf, Tonni and Rowshonur Rahman Rizvy) for the visual approach.

## Verification

- 176 backend/evaluation tests pass, including two new status regressions.
- Frontend typecheck and build pass.
- Six Selenium flows pass; a temporary seventh check captured the three README screenshots from a fresh synthetic database.
- Reviewed the API status page in Chrome at desktop and 390-pixel viewport widths. No horizontal overflow.
- Checked the new documentation links.

## Handoff

Use docs/README.md to locate current references. When redesigning a screen, refresh its README screenshot if the existing image is outdated. Keep the project state and team board current; follow the current API contract and team ownership. The API status page will deploy when the branch is merged and Render deploys the new main revision.

AI assistance: Codex drafted and implemented the changes and ran the checks, at Maruf's request. Recorded in AI-USAGE.md.
