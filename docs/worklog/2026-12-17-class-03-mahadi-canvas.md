# Class 03 homework: product canvas, boxes 5 and 6

- Prepared by: Mohammad Mahadi Hasan, with an AI assistant
- Branch: `feature/class-03-mahadi`
- Date: 2026-12-17

## What was done
Rewrote boxes 5 (features) and 6 (where AI helps) in `docs/homework/class-03/3-product-canvas.md`, as Maruf asked in "Requests waiting for a person". Nothing else in that file was changed: boxes 1 to 4, 7 and 8 are Maruf's.

- Box 5 now has a column "Where it stands today", so a plan is not read as a finished product. Each feature says built, built in replay mode, stand-in, planned or not built.
- Box 6 now explains what the AI does in each step, what checks it, and what is built. The interview row describes what the gateway really does: duties marked said, documented or suggested, one follow-up question, and a reply that is thrown away if it has no proof or an extra field. The cover plan row says an AI is planned and a plain stand-in is used today. A closing paragraph states the honest limit: no live model yet, every answer is a labelled replay, and the recordings came from the answer keys.

Corrected the same day, after Maruf merged #47 (interview, Cover and audit screens): box 5 first said those screens were not built. It now says they are, and that the cover proposal and rules behind the Cover tab are still stand-ins.

## Why
The canvas is a hypothesis built from planning documents. The homework asks for it to be true, so these two boxes are written from the code and the project state, not from the plan.

## How it was checked
Each claim was compared with `docs/PROJECT-STATE.md` ("What works now"), `backend/app/ai/gateway.py` and `backend/app/cover_stubs.py` on `main` at 17 December 2026. Documents only, no code, so no tests were added. The full test run on `main` was 110 passed.

## Checked, not changed: the "Where AI fits" table in `4-modules-and-screens.md`
That file is Tonni's, so nothing was edited. Four points for her and Maruf:
1. The Cover row says "with a reason". The contract proposal uses `rationale`, because the data guard bans the word `reason`. Suggest "with a short explanation".
2. The "Map, job description" row says the AI finds what the document mentions that the employee did not. In the gateway those become **documented** duties (with a job description line). A **suggested** duty is a different thing: a guess found in neither the interview nor the document. The "employee answers each as a question" part applies only to suggested ones.
3. The Map, Cover, Hold and Fit rows describe the plan. Only the interview exists today, in replay mode. The "Built today and not yet" paragraph is correct.
4. "Ask one question at a time in Bangla, English or Banglish" is true of the recorded replies, not yet of a live model.

## Not finished
- Interview 2 (someone who took a long leave and came back) is not done. It must be a real conversation. `interviews/interview-2-returner.md` is untouched.
- After the interviews, boxes 5 and 6 should be marked confirmed, changed or dropped.

## AI assistance
Claude Code drafted both boxes from the repository. Mohammad Mahadi Hasan asked for them and is expected to read and rewrite them in his own words before review, as the homework asks. Recorded in `AI-USAGE.md`.
