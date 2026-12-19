# Contributing to Shetu

Start with [AGENTS.md](AGENTS.md), the [project state](docs/PROJECT-STATE.md), and the [team board](docs/TEAM-BOARD.md). The team board identifies owners and work that is already in progress.

## Workflow

1. Pull the latest main branch and check open pull requests before editing.
2. Choose a task in your own area. Create an Issue and a focused branch.
3. Implement the task and run the relevant tests. Keep the shared API contract stable unless the affected owners agree to a change.
4. Update the project state, your board row, relevant code explanation and a handoff entry. Add a worklog and record AI use when applicable.
5. Open a pull request and request review from a teammate. The reviewer approves and merges when checks pass.

## Review checklist

- The change matches the task and existing product rules.
- API permissions and synthetic-data constraints are preserved.
- Tests and build checks relevant to the change pass.
- New documentation is linked from the index or the relevant owner guide.
- The member can explain the change and any unfinished work.

Use [AGENTS.md](AGENTS.md) for the complete coordination rules and source conventions. Class 03 homework belongs in [the homework repository](https://github.com/team-anomaly-ai/cse3422-lab03-homework).
