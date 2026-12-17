# T11 review fixes

- Author: Maruf
- Branch: feature/t11-review-fixes
- Date: 2026-12-17

## What I did
Nazha reviewed #43 after it was merged. I fixed what was wrong in my code and in the contract:
1. An approved plan is locked: `PUT .../availability` and `PATCH .../duties/{id}` now answer 409 `plan_already_approved` instead of leaving `approved: true` next to failing findings.
2. R4 (`check_capacity`) now gives a failing finding for an assignment whose duty is not confirmed any more, and does not count that duty's hours.
3. `PATCH .../assignments/{id}` refuses dates outside the leave (422 `invalid_dates`).
4. `propose` turns a `GatewayError` into 502, or 503 for `live_not_configured` and `bad_mode`, ready for T12.
5. `docs/API-CONTRACT.md` lists the exact dict keys the rules receive and return, and every error code. `docs/UPDATE-2-PLAN.md` says `rationale`, not `reason`.
6. `docs/PROJECT-STATE.md` now lists #43 and #44, and says the repository is public (it said private).

5 new tests, and they fail without the fixes. 115 tests pass.

## Why
An approved plan must never sit next to a failing rule, and the contract must say exactly what the rules receive, or T13 cannot match it.

## Not finished / known problems
- The contract is still a proposal until Tonni, Mahadi and Nazha confirm it.
- Her R4 follow-ups (partial weeks, overlapping duties, float tolerance) stay with her in T13.
- I do not know when the repository became public.
