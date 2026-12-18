# Sunday 20 December: project update outline

One page for the team. About 50% of the project: a working backend and frontend, hosted online, every member shows their own part. **Time per person is not confirmed; this assumes about 2 minutes each.** Say only what you can show and explain.

**Live app:** https://shetu-lab.vercel.app (API on Render, database on Neon). Sign in with a demo account; the password is in `backend/README.md`. All data is synthetic.

## Before we start (Maruf, 5 minutes early)

1. Open the live app once so the free Render server wakes up (the first request after a pause takes about 30 seconds).
2. Sign in as Nusrat, send one interview answer, and check the badge says **Live AI**. If it says replay or fails, use the "recorded example answer" button and say so.
3. Have the local copy ready as a backup (`start-shetu.bat`).

## Who shows what

| Order | Who | Shows | Say honestly |
|---|---|---|---|
| 1 | Maruf | What Shetu is in one sentence. The hosting (Vercel, Render, Neon). The backend: sign-in, permission checks, the interview and cover routes, the audit trail. The live AI interview | The AI model is live only in the interview; the cover proposal is a recording (replay) |
| 2 | Mahadi | The AI gateway: how a task is asked, checked and returned. The replay replies for the three synthetic cases. `propose_cover`: who takes each duty and why | The cover proposal comes from recorded replies, not a live model. Hold and Fit have no AI yet |
| 3 | Nazha | The rules: R1 and R2 (evidence and confirmation), R3 (every day covered), R4 (weekly capacity), R9 (only the manager approves), with their tests. Show approval refused for an uncovered day. The browser tests (6, they run on Windows and macOS) | Rules R5 to R8 are not written. The browser tests run on our machines, not in CI |
| 4 | Tonni | The screens: sign-in, case list, the four-stage bridge, the Role Map with evidence, confirm and remove, the Cover tab with rules and approval, the audit log | The Hold and Fit screens are not built. Overview and People: only if they are merged by Saturday night |

## The flow we click through (one pass, in this order)

1. Sign in as the **employee** (Nusrat). Map tab: answer the interview, see duties with evidence, confirm them.
2. Sign in as the **manager** (Shirin). Cover tab: propose cover, read why each duty went to that colleague, see the rules list. Leave one day uncovered: approval stays disabled and names the duty and date. Fix it, approve.
3. The **audit log** shows each step with who and when. The approved plan is locked.
4. Sign in as **HR** (Farhana): she can read the plan and the log but cannot approve.

## Not done yet (say it before they ask)

- Hold (re-planning when something changes) and Fit (the return plan): not built.
- Rules R5 to R8 and the return explanation.
- A "My duties" view for cover colleagues.
- No real users have tried it; no model accuracy measurement yet (the replay replies were written from the answer keys, so they test the plumbing, not the model).

## If something goes wrong

| Problem | Do this |
|---|---|
| Live site slow or blank | Wait 30 seconds and reload; Render was asleep |
| AI answer fails | Click "Use the recorded example answer" and say it is a recording |
| Site down | Run the local copy with `start-shetu.bat` (http://localhost:5173) |
| Sign-in fails | Password is in `backend/README.md`; user ids are `u-nusrat`, `u-shirin`, `u-farhana` |
