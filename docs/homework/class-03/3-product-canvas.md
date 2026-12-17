# Product canvas: Shetu

Class 03 homework, item 3.

**Status: a draft built from our own planning documents.** The homework asks for the canvas to be based on what users told us. Interviews are in `2-user-interviews.md` and are not done yet, so every box below is a hypothesis. After the interviews, mark each box confirmed, changed or dropped.

## 1. User

The manager who plans and approves the cover for a long leave. They use it most. The person on leave is the one Shetu protects, and the organization is the customer. Starting with maternity leave, the longest planned leave, and designed for any planned leave of about two weeks or more. Not "everyone": it is not for day-to-day task management.

## 2. Pain

- Duties that live only in someone's head are never handed over.
- Cover plans are made in a meeting and nobody checks that the people covering have the time.
- Temporary cover quietly becomes permanent, and the person returns to a smaller job.
- Nobody keeps a record of who agreed to what.

How people cope today (to confirm in interviews): a handover document, a meeting, a WhatsApp group, a spreadsheet.

## 3. Core job

Keep one role intact through one absence: every duty has an owner on every date, and the duties return in a way the employee agreed to.

## 4. Type and modules

A role-continuity workflow system, close to HR software but built around one leave case instead of general leave booking. Modules:

- **Role Map:** an AI interview and the job description produce the list of duties, each with its evidence.
- **Cover plan:** who holds each duty, from which date, checked against spare hours.
- **Hold:** changes during the leave, reported in one sentence.
- **Fit:** the return: what comes back, what changed, and what the employee agreed to.
- **Audit and people:** the record of every proposal and decision.

## 5. Features

The first column says how important a feature is. The last says where it really stands today, so nobody reads a plan as a finished product.

| Priority | Feature | Where it stands today |
|---|---|---|
| Must | Sign-in with four roles (employee, manager, cover colleague, HR), and a permission check on every request | Built |
| Must | An AI interview that builds a Role Map where every duty shows its evidence: the employee's own words, a line of the job description, or a guess that stays a question | Built, with its own screen, in replay mode (no live AI yet). Each answer is shown as "Recorded reply (replay)" |
| Must | The employee confirms or removes each duty | Built: a Confirm and a Dismiss button on each duty |
| Must | A cover plan with a coverage rule, and manager approval | The Cover tab is built: propose, check, approve. But the proposal and the rules are stand-in code, not yet the real AI or the real rules, and the shapes are proposed, not yet agreed |
| Should | Capacity check week by week | Planned. A stand-in exists |
| Should | Change reports in one sentence, with a repaired plan | Not built |
| Should | A return check that blocks a silent permanent change | Not built |
| Should | An audit log of every proposal and decision | Built: an Audit log screen lists the recorded events |
| Could | Leave calendar. Ownership timeline and hourglass chart. Email links for cover colleagues | Not built |
| Could | Voice input in Bangla. Return explanation in Bangla and English | Not built |
| Not now | Payments, live integrations, scoring or ranking of people, autonomous AI agents | On purpose |

## 6. Where AI helps

| Step | What the AI does | What code or a person does | Today |
|---|---|---|---|
| Interview | Reads the employee's answer, in Bangla, English or Banglish, and drafts duties. Each duty is marked **said** (their exact words), **documented** (a line of the job description) or **suggested** (a guess, shown only as a question). It also asks one follow-up question | A gateway checks the AI's reply has exactly the right shape and throws it away if a duty has no proof or has an extra field such as a reason. Rule R1 checks every quote is really in the employee's words. The employee confirms each duty | Built, in replay mode: the gateway answers from recordings. Checked on three synthetic cases (English, Banglish, Bangla) |
| Cover plan | Proposes a colleague for each duty, with a short explanation | Rules check coverage and capacity. The manager approves | Planned. The "Propose cover" button works today, but a plain stand-in, not an AI, picks the colleague with the most spare hours |
| Change report | Turns one sentence into a structured change | Rules recompute dates and impact. The manager approves | Not built |
| Return | Explains the comparison in plain words | Code computes it. The employee decides | Not built |

The AI never approves anything, never computes a date or an hour, and never sees a reason for leave. Every AI answer goes through one gateway and is checked before anyone sees it.

**Honest limit.** No live AI model is connected yet, because the team has not chosen a provider. Every AI answer today is a recording, and the server labels each one "replay". The recordings were written from the answer keys, so our tests show the checking works, not how good a real model is. That is still to be measured.

## 7. Money

The customer is an organization. A likely model is a per-leave or per-seat charge, plus pilots with NGOs. This is a hypothesis and has not been checked with any customer. The lab build has no payments. See `5-payments.md`.

## 8. Proof

The numbers that would show it works, none of which we have measured on real users yet:

- Share of duties the AI finds that the employee confirms, and share it invents (measured now on synthetic cases with answer keys).
- Duty-days left without an owner in a plan: before Shetu (handover document) and with Shetu.
- Time from "leave announced" to "cover plan approved".
- Whether the employee came back to the same role, as they and their manager see it.

Honest limit: today the evidence is synthetic cases and tests. We have no results from real users.
