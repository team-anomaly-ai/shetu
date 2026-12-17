# Modules and main screens

Class 03 homework, item 4. Navigation, the core flow, and exactly where AI fits.

The screen layout follows our Congress build (shetu-congress), which is our team's parallel project. The four leave tabs below (Map, Cover, Hold, Fit) are a proposal: the team has not yet decided between three tabs and four. Today's app has Map, Hold and Fit.

## Modules

| Module | What it covers | Screens |
|---|---|---|
| Access | Sign-in, four roles, a permission check on every request | Sign in |
| Workspace | What needs a person's attention, all leaves at a glance | Overview, Leaves list |
| Map | The AI interview and the Role Map with evidence | Leave, Map tab |
| Cover | Who holds each duty, spare hours, approval | Leave, Cover tab |
| Hold | Changes during the leave | Leave, Hold tab |
| Fit | The return, and what the employee agreed to | Leave, Fit tab |
| Record | Every proposal and decision, and the people involved | Audit log, People |

## Navigation

```mermaid
flowchart LR
    S[Sign in] --> O[Overview]
    O --> L[Leaves list]
    O --> V[One leave]
    L --> V
    O --> P[People]
    O --> A[Audit log]
    V --> M[Map tab]
    V --> C[Cover tab]
    V --> H[Hold tab]
    V --> F[Fit tab]
```

A sidebar on the left holds Overview, Leaves, People and Audit log. A top bar shows who is signed in and a sign-out. Inside a leave, the bridge across the top is the tab bar for the four stages, and it opens on the current stage.

What each role sees:

| Role | Sidebar | Mostly works in |
|---|---|---|
| Employee | Overview, their own leave | Map (interview, confirm duties), Fit (decide on the return) |
| Manager | Overview, Leaves, People, Audit log | Cover (approve the plan), Hold (decide changes) |
| Cover colleague | Overview (duties they hold) | Answers an availability question |
| HR | Everything, read access to every leave | Audit log, exceptions |

## Main screens

| Screen | What is on it |
|---|---|
| Sign in | Demo accounts and a user id and password form |
| Overview | A greeting, four numbers for managers and HR (on leave now, starting in 60 days, plans awaiting approval, duties held by cover), a leave calendar, and a "Needs your attention" list. Employees see only their own leave |
| Leaves list | A table: employee, leave dates, progress, current stage, manager |
| Leave, header and bridge | Who, their job title, dates, length in weeks, manager, and the stage tabs |
| Map tab | An interview chat on one side and the Role Map on the other. Each duty has an evidence tag (Said, Documented, Suggested) and Confirm and Remove buttons |
| Cover tab | A table of duty, proposed owner and the reason. A load bar for each colleague. A rules list with pass or fail. An Approve button that stays disabled until every rule passes |
| Hold tab | Changes reported so far with Accept and Reject, and a box to report a change in one sentence. Locked until the cover plan is approved |
| Fit tab | The job then and now, a Return or Keep choice for any duty that moved to a colleague for good, and a short explanation of the return |
| People | Name, role, team and how many duties each person covers. No scores or rankings |
| Audit log | Who did what and when. Managers and HR only |

## Core flow (the shortest happy path)

For the employee, from sign-in to a confirmed Role Map:

1. Sign in.
2. Open their leave.
3. Start the interview and answer the questions.
4. Review the Role Map and confirm or remove each duty.

For the manager, from sign-in to an approved cover plan:

1. Sign in.
2. Open the leave from "Needs your attention".
3. Open the Cover tab and propose cover.
4. Read the reason for each duty and fix anything the rules list marks as failing.
5. Approve. This button works only when every rule passes.

## Where AI fits

| Where | The AI's job | Who decides |
|---|---|---|
| Map, interview | Ask one question at a time. Draft the duties with the employee's own words | Rules check the quotes. The employee confirms |
| Map, job description | Find what the document mentions that the employee did not | The employee answers each as a question |
| Cover | Propose a colleague for each duty, with a reason | Rules check coverage and capacity. The manager approves |
| Hold | Read one sentence and turn it into a structured change | Rules recompute the impact. The manager approves |
| Fit | Explain the return in Bangla and English | Code computes the comparison. The employee decides |

Nowhere does the AI approve, set a date or calculate hours.

## Screens from the running app

These are screenshots of the real app (React and FastAPI on one laptop), taken on 17 December 2026 with synthetic demo people. They are not mock-ups. The AI part is a **recording** (replay) and the Cover proposal is a **stand-in**, and each screen says so; no live AI model is connected yet. The Cover screens follow the Congress build's layout in our own stack (decision 35, proposed).

**1. Sign in.** Demo accounts for the four roles, and a user id and password form.

![Sign in](images/screen-1-sign-in.png)

**2. Leave cases.** The cases this person may read, each with a small four-stage progress line (Map, Cover, Hold, Fit).

![Leave cases](images/screen-2-leave-cases.png)

**3. A leave, Map tab (the employee's view).** The bridge across the top is the tab bar. Under it: the interview (the employee's own words are kept as evidence), then the Role Map. Each duty shows where it comes from (Said, Documented, Suggested) and has Confirm, Dismiss and hours controls. The AI never confirms anything. The "Recorded reply (replay)" tag shows the answer came from a recording.

![Map tab](images/screen-3-map-interview-role-map.png)

**4. A leave, Cover tab (the manager's view), plan blocked.** The AI proposed owners; the manager moved one duty to a colleague with too few spare hours. Rule R4 names the person and the week, and the Approve button stays off. Rule R3 checks every day of the leave has an owner.

![Cover tab, blocked](images/screen-4-cover-blocked.png)

**5. Cover tab after approval, with the audit log.** The manager fixed the plan and approved it. The plan is locked, the stage moved on to Hold, and the audit log shows who did what and when.

![Cover tab, approved](images/screen-5-cover-approved-audit.png)

## Built today and not yet

Built (merged or in review): sign-in, the leaves list, the leave page with the four-stage bridge, the interview and the Role Map with confirm, dismiss and hours (T6), the Cover tab with the rules R3, R4 and R9 as stand-ins, approval and the audit log (T14, part), the evidence rules R1 and R2. Not built: the overview with the calendar and "Needs your attention" list, the People page, the Hold and Fit tabs, and the real AI proposal and the real rules R3 to R9 (they are stand-ins). Hold and Fit show a plain "not part of the app yet" panel.
