# Handoff: redesign every screen from the Congress build

- Author: Ahmad Maruf Hossain (Maruf)
- Branch: docs/redesign-from-congress
- Date: 2026-12-18

## What I did
Wrote `docs/REDESIGN-FROM-CONGRESS.md`, a handoff for Tonni's AI assistant: look at the Congress repository (`team-anomaly-ai/shetu-congress`), then redesign each of our screens, top to bottom, so it works and looks like the Congress screen. It maps every Congress source file to our file, gives the order (the Sunday demo first), and lists what must not change. Added a row in "Requests waiting for a person" and a Handoff log line on `docs/TEAM-BOARD.md`.

## Why
Decision 35 says the screens are rebuilt from the Congress build's layout. The Congress build is further along, and the project update on Sunday 20 December needs the screens to look finished. Without a written brief, each assistant would guess which screens to change and how far to go.

## How it works
Documents only. No code, data shape or route changed. The brief keeps our stack (React, Vite, plain CSS), our API and contract, the Selenium `data-testid` hooks and the `AGENTS.md` rules, and asks for one screen per pull request with the Congress source named in each worklog.

## How I tested it
Read the Congress repository's file list and `DESIGN.md` and checked that every Congress file named in the table exists, and that every `data-testid` named in the brief exists in `frontend/src/`. Nothing to run.

## Not finished / known problems
- Tonni has not read it yet; the pull request comment mentions her.
- Congress screens with no route in our API (`leaves/new`, `compliance`, `cover/[token]`, `docs`, `tour`) are left out on purpose.
