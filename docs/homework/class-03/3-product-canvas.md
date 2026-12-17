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

| Priority | Feature |
|---|---|
| Must | Sign-in with four roles (employee, manager, cover colleague, HR). AI interview that builds a Role Map with evidence. The employee confirms or removes each duty. A cover plan with a coverage rule. Manager approval |
| Should | Change reports in one sentence with a repaired plan. Capacity check week by week. Return check that blocks a silent permanent change. Audit log |
| Could | Leave calendar. Ownership timeline and hourglass chart. Email links for cover colleagues. Voice input in Bangla. Return explanation in Bangla and English |
| Not now | Payments, live integrations, scoring or ranking of people, autonomous AI agents |

## 6. Where AI helps

| Step | What the AI does | What code or a person does |
|---|---|---|
| Interview | Asks one question at a time in Bangla, English or Banglish. Drafts duties with the employee's own words | Rules check every quote against what the employee really said. The employee confirms |
| Cover plan | Proposes a colleague for each duty, with a reason | Rules check coverage and capacity. The manager approves |
| Change report | Turns one sentence into a structured change | Rules recompute dates and impact. The manager approves |
| Return | Explains the comparison in plain words | Code computes it. The employee decides |

The AI never approves anything, never computes a date or an hour, and never sees a reason for leave.

## 7. Money

The customer is an organization. A likely model is a per-leave or per-seat charge, plus pilots with NGOs. This is a hypothesis and has not been checked with any customer. The lab build has no payments. See `5-payments.md`.

## 8. Proof

The numbers that would show it works, none of which we have measured on real users yet:

- Share of duties the AI finds that the employee confirms, and share it invents (measured now on synthetic cases with answer keys).
- Duty-days left without an owner in a plan: before Shetu (handover document) and with Shetu.
- Time from "leave announced" to "cover plan approved".
- Whether the employee came back to the same role, as they and their manager see it.

Honest limit: today the evidence is synthetic cases and tests. We have no results from real users.
