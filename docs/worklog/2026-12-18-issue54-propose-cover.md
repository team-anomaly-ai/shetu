# Issue #54: T12, propose_cover in the AI gateway

- Prepared by: Mohammad Mahadi Hasan, with an AI assistant
- Branch: `feature/t12-propose-cover`
- Date: 2026-12-18

## What was done
`propose_cover(duties, candidates)` in `backend/app/ai/gateway.py`, its data shapes, prompt, replay adapter and recorded answers (`fixtures/cover/recorded_cover.json`), and `backend/tests/test_gateway_cover.py`. `routes/cover.py` now imports it, and the T12 stand-in is removed from `cover_stubs.py`. The contract (section 3) was implemented as written.

## How it was tested
`python -m pytest`: 128 passed locally (115 before, 13 new). Maruf's cover route tests pass against the real function. Not tried in a browser.

## Not finished / known problems
- Replay only. The recorded answers are hand-written per duty title and do not react to spare hours, so they show the plumbing, not suggestion quality.
- A new duty with no recorded answer gets `replay_no_match`.
- `CoverPanel.tsx` (Tonni) still labels the result "Stand-in proposal (replay)".

## AI assistance
Claude Code wrote the code, tests and documents. Recorded in `AI-USAGE.md`.
