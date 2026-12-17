# Interview, Cover and audit screens (T6, T14 in part)

- Author: Maruf, for Tonni (she is co-author)
- Branch: feature/t14-cover-screens
- Date: 2026-12-17

## What I did
Built, in Tonni's frontend files and in the Congress look, the screens the Sunday project update needs:
- the bridge now has four stages (Map, Cover, Hold, Fit) in `stages.ts`, `Bridge.tsx` and the case list dots;
- the interview and the Role Map controls: confirm, dismiss and hours (`InterviewPanel.tsx`, `DutyControls.tsx`);
- the Cover tab: propose, change the owner, spare hours, the rules list, approval (`CoverPanel.tsx`);
- the audit log (`AuditPanel.tsx`);
- the API calls and types for all of it, written from the contract.
The backend plan now also carries `cover_person_name` and `person_name`, so the Cover tab needs no call to the people list (the employee may not call it).
I also took screenshots of the real app for homework item 4 and put them in `docs/homework/class-03/images/`. The screenshots come from the real app running on a scratch database, with synthetic people.

## Why
We need a working backend and frontend for the project update on Sunday 20 December, and Tonni's T6 and T14 were not started.

## How I checked it
`npm run typecheck` and `npm run build` pass; 115 backend tests pass. I ran the whole flow in Chrome with a throwaway Selenium script that I did not commit: the employee answers the interview, confirms duties and states hours; the manager proposes cover, sees a blocked plan (rule R4 names the person and the week, Approve stays off), fixes it, approves; the audit log lists every step.

## Not finished / known problems
- Not built: the overview (numbers, calendar, needs-attention list) and the People page. Hold and Fit say they are not built.
- Replies are recordings and the cover proposal and rules are stand-ins until T12 and T13 merge. The screens say so.
- No automated frontend tests. Nazha owns the cover Selenium flow (T13); her `e2e/conftest.py` cannot start `npm` on Windows (`FileNotFoundError`), so on Windows start the servers yourself and set `SHETU_E2E_URL`.
- Tonni has not reviewed any of this yet.
