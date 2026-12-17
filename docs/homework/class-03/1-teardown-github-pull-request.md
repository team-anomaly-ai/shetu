# Teardown: the GitHub pull request page

Class 03 homework, item 1. Team Anomaly, project Shetu.

**The app:** GitHub, and in particular the pull request page (the conversation, the checks and the merge box). We use it every day: every change to this project goes through a pull request that another member must approve before it can be merged.

**Why this one.** The merge box is the same pattern Shetu needs. It shows what is blocking a decision (a review is required, a check failed, there is a conflict), keeps the button disabled until the blockers are gone, and leaves the final decision to a person. Shetu's cover plan has the same shape: the AI proposes, rules check, and the manager approves only when every rule passes.

Check each statement against the live screen and attach one or two screenshots of a pull request page before submitting. This table was written from daily use, not from a screen recording.

## The seven lenses

| Lens | GitHub pull request page | What we do in Shetu |
|---|---|---|
| 1. Users and job | A developer who wants a change reviewed and merged, and a reviewer who wants to decide safely. The job: get a change into `main` without breaking it | The manager who must approve a cover plan, and the employee who must confirm their own duties. The job: keep one role intact through one leave |
| 2. Navigation | Repository tabs: Code, Issues, Pull requests, Actions, Projects, Settings. Inside a pull request: Conversation, Commits, Checks, Files changed | A sidebar with Overview, Leaves, People and Audit log. Inside a leave: the bridge with its stage tabs (Map, Cover, Hold, Fit) |
| 3. Core flow | Notification or "Pull requests" tab, open the pull request, read the diff, approve, wait for checks, merge. About six taps from the list to merged | Overview, "Needs your attention", open the leave, Cover tab, propose, read the reasons and rules, approve. About six taps, and the last one is disabled until every rule passes |
| 4. UI patterns | A timeline of events, status tags (Open, Merged, Closed), a checks list with green and red marks, a side panel for reviewers and labels, avatars | Panels with a title and one grey sentence, evidence tags (Said, Documented, Suggested), a rules list with pass and fail, avatars for people |
| 5. UX details | Empty state ("No open pull requests"). Blocked state with the reason in words ("Review required", "This branch has conflicts that must be resolved"). A disabled merge button that says why. The page reloads its checks without leaving | Every screen gets a loading, empty and error state. A blocked approval always names the rule, the duty and the first uncovered date. Nothing is blocked without a reason on screen |
| 6. Business | Free for individuals and public repositories. Paid plans per user for teams and organizations, with more control (for example, protecting `main` on a private repository needs a paid plan, which we ran into). Copilot is a separate subscription | The customer is an organization, not the employee. A per-leave or per-seat charge is the likely model. See `5-payments.md`. Not built, not validated with a customer |
| 7. AI and data | Copilot can summarize a pull request and leave review comments. A Copilot review is advice: it does not approve the change, and people still decide. Data: history, checks, reviews | The AI interviews in Bangla, English or Banglish, proposes cover, reads a one-sentence change report and explains the return. It never approves anything and never decides a date or an hour. Same idea as GitHub: the AI helps, a person decides |

## What we take from it

1. **Show the blocker, not just the disabled button.** We will copy the merge box pattern for the cover plan approval: one box, every blocking rule listed with its reason, the approve button disabled until the list is empty.
2. **A person has the last word, and the record shows who.** Every approval writes an audit event with who and when, like the timeline on a pull request.
3. **A queue of what needs you.** GitHub's "review requested" list is our "Needs your attention" list on the overview.

## What we would change

GitHub is built for people who already know what a diff is. Shetu's users are managers and employees who do not. So our blocked messages are written as sentences about duties and dates ("Tania's monthly report has no owner from 3 December"), not as check names.
