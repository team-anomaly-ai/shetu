# FILE:        backend/app/cover_stubs.py
# PURPOSE:     Stand-ins for the cover rules R3, R4 and R9, so the cover routes and screens work before the
#              real rules are merged.
# OWNER:       Maruf (stand-in only). Real owner: Nazha (board row T13)
# DEPENDS ON:  docs/API-CONTRACT.md, "Cover plan", "Finding" and the signatures under "Python signatures"
# USED BY:     backend/app/routes/cover.py
# STATUS:      STUB(T13) for check_coverage, check_capacity, may_approve. STUB(T12) is gone: `propose_cover`
#              is real, in app/ai/gateway.py. They follow the contract exactly, so replacing a stub is a
#              change of one import in routes/cover.py. Delete this file when the real rules are merged.
# DATA:        Synthetic only. No reason for leave, no medical or family details, ever.
# AI NOTE:     STUB(T13): these rule functions are real logic, but Nazha owns the rules and may change
#              their messages and edge cases. Her tests replace mine.

from datetime import date, timedelta
from typing import Any

# --------------------------------------------------------------------------- the rules (STUB T13)


def _day(d: date) -> str:
    return f"{d.day} {d:%B %Y}"


def _finding(rule: str, ok: bool, message: str, **more: Any) -> dict[str, Any]:
    """A Finding as a plain dict with the contract's field names (docs/API-CONTRACT.md, "Finding")."""
    base = {"rule": rule, "ok": ok, "message": message, "duty_id": None, "person_id": None,
            "first_uncovered_date": None, "week_start": None}
    return {**base, **more}


def check_coverage(duties: list[dict], assignments: list[dict], leave_start: date, leave_end: date) -> list[dict]:
    """R3: every confirmed duty has an owner on every day of the leave.

    Returns one Finding per confirmed duty. A failing one carries `first_uncovered_date`, so the screen
    can say which duty and which day. A duty nobody confirmed is not checked: only confirmed duties
    count (rule R2).
    """
    findings = []
    for duty in duties:
        if duty["confirmation"] != "confirmed":
            continue
        spans = sorted(
            (a["start_date"], a["end_date"]) for a in assignments if a["duty_id"] == duty["id"]
        )
        cursor = leave_start
        for start, end in spans:
            if start > cursor:
                break  # a gap begins at `cursor`
            cursor = max(cursor, end + timedelta(days=1))
        if cursor > leave_end:
            findings.append(_finding("R3", True, f"'{duty['title']}' has an owner on every day of the leave.", duty_id=duty["id"]))
        else:
            findings.append(
                _finding(
                    "R3", False, f"'{duty['title']}' has no owner from {_day(cursor)}.",
                    duty_id=duty["id"], first_uncovered_date=cursor,
                )
            )
    return findings


def _monday(d: date) -> date:
    return d - timedelta(days=d.weekday())


def check_capacity(
    duties: list[dict],
    assignments: list[dict],
    availability: list[dict],
    leave_start: date,
    leave_end: date,
    names: dict[str, str] | None = None,
) -> list[dict]:
    """R4: no colleague carries more weekly hours than they said they can spare, week by week (Monday to Sunday).

    Unknown stays unknown: if a held duty has no hours, or a colleague has no recorded spare hours, the
    finding fails and says so. Code never guesses a number. `names` (id to display name) only makes the
    messages readable; it is optional.
    """
    names = names or {}
    by_duty = {d["id"]: d for d in duties}
    spare = {a["person_id"]: a["spare_hours_per_week"] for a in availability}
    findings = []
    # An assignment to a duty that is no longer confirmed (for example dismissed after the proposal) is
    # a failing finding, never silently dropped and never counted in anyone's hours.
    live = []
    for a in assignments:
        duty = by_duty[a["duty_id"]]
        if duty["confirmation"] == "confirmed":
            live.append(a)
        else:
            findings.append(
                _finding(
                    "R4", False,
                    f"'{duty['title']}' is not confirmed any more, so its cover assignment cannot count. Propose cover again.",
                    duty_id=duty["id"], person_id=a["cover_person_id"],
                )
            )
    assignments = live
    people = sorted({a["cover_person_id"] for a in assignments})
    for person in people:
        who = names.get(person, person)
        mine = [a for a in assignments if a["cover_person_id"] == person]
        unknown = [by_duty[a["duty_id"]] for a in mine if by_duty[a["duty_id"]]["hours_per_week"] is None]
        if person not in spare:
            findings.append(_finding("R4", False, f"No spare hours are recorded for {who} yet.", person_id=person))
            continue
        if unknown:
            findings.append(
                _finding(
                    "R4", False,
                    f"The hours for '{unknown[0]['title']}' are unknown, so {who}'s load cannot be checked.",
                    person_id=person, duty_id=unknown[0]["id"],
                )
            )
            continue
        week = _monday(leave_start)
        over = None
        while week <= leave_end:
            week_end = week + timedelta(days=6)
            hours = sum(
                by_duty[a["duty_id"]]["hours_per_week"]
                for a in mine
                if a["start_date"] <= week_end and a["end_date"] >= week
            )
            if hours > spare[person]:
                over = (week, hours)
                break
            week += timedelta(days=7)
        if over is None:
            findings.append(_finding("R4", True, f"{who} stays within {spare[person]:g} spare hours a week.", person_id=person))
        else:
            findings.append(
                _finding(
                    "R4", False,
                    f"{who} would carry {over[1]:g} hours in the week of {_day(over[0])}, but has {spare[person]:g} spare.",
                    person_id=person, week_start=over[0],
                )
            )
    return findings


def may_approve(user_id: str, manager_id: str) -> dict:
    """R9: only the manager of the case approves a plan."""
    if user_id == manager_id:
        return _finding("R9", True, "The manager of this leave is approving.")
    return _finding("R9", False, "Only the manager of this leave can approve the plan.")


# --------------------------------------------------------------------------- propose_cover (STUB T12)
