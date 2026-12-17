# FILE:        backend/app/routes/cover.py
# PURPOSE:     The cover plan: the AI proposes who holds each confirmed duty, rules R3 (coverage), R4
#              (capacity) and R9 (only the manager approves) check it, and the manager approves. Also the
#              audit log and the people list. "AI proposes, rules check, people decide."
# OWNER:       Maruf (board row T11)
# DEPENDS ON:  app/cover_stubs.py (STUB(T12) propose_cover, STUB(T13) R3, R4, R9); app/models.py;
#              app/security.py; docs/API-CONTRACT.md ("Cover plan" and the cover routes, proposed T10)
# USED BY:     the React Cover tab, overview and audit screens (Tonni, T14); backend/tests/test_cover.py
# STATUS:      PARTIAL: the routes are real; the AI proposal and the rules are stand-ins (STUB(T12),
#              STUB(T13)) until Mahadi's and Nazha's parts are merged. Replace the import below.
# DATA:        Synthetic only. No reason for leave, no medical or family details, ever.
# SECURITY:    Every route checks who is calling on the server. Only the manager of the case proposes,
#              changes, records availability and approves (rule R9). The employee and HR may read.
#              A cover colleague gets 403 on a case for now.
# AI NOTE:     The model never sets a date or a number: the route sets start and end to the whole leave
#              and reads hours only from duties a person filled in. Approval re-runs the rules on what
#              is stored, so a stale screen cannot approve a plan that no longer passes.

import secrets
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.schemas import GatewayError
from app.cover_stubs import (  # STUB(T12), STUB(T13): swap these imports for the real modules when merged
    Candidate,
    CoverDuty,
    check_capacity,
    check_coverage,
    may_approve,
    propose_cover,
)
from app.db import get_db
from app.errors import ApiError
from app.models import Assignment, AuditEvent, Availability, Case, Duty, User
from app.schemas import (
    AssignmentPatch,
    AuditEventOut,
    AvailabilityRequest,
    CoverPlanOut,
    PersonOut,
)
from app.security import can_read_case, current_user

router = APIRouter(prefix="/api", tags=["cover"])


def _case_for_reading(case_id: str, user: User, db: Session) -> Case:
    """Load the case or fail: 404 if unknown, 403 if this user may not read it."""
    case = db.get(Case, case_id)
    if case is None:
        raise ApiError(404, "case_not_found", f"There is no case {case_id}.")
    if not can_read_case(user, case):
        raise ApiError(403, "forbidden", "You are not allowed to see this case.")
    return case


def _case_for_manager(case_id: str, user: User, db: Session) -> Case:
    """SECURITY (rule R9): only the manager of the case may change the plan. HR may read, not change."""
    case = db.get(Case, case_id)
    if case is None:
        raise ApiError(404, "case_not_found", f"There is no case {case_id}.")
    if not (user.role == "manager" and case.manager_id == user.id):
        raise ApiError(403, "forbidden", "Only the manager of this case can do this.")
    return case


def _plain(rows: list, fields: tuple[str, ...]) -> list[dict]:
    return [{f: getattr(r, f) for f in fields} for r in rows]


def _names(db: Session) -> dict[str, str]:
    return {u.id: u.name for u in db.scalars(select(User)).all()}


def _audit(db: Session, case: Case, user: User, action: str, duty_id: str | None = None) -> None:
    db.add(AuditEvent(case_id=case.id, actor_id=user.id, action=action, duty_id=duty_id, at=datetime.now(timezone.utc)))


def build_plan(case: Case, db: Session) -> dict:
    """The Cover plan of a case, with the rules recomputed from what is stored right now."""
    assignments = db.scalars(select(Assignment).where(Assignment.case_id == case.id).order_by(Assignment.id)).all()
    availability = db.scalars(select(Availability).where(Availability.case_id == case.id).order_by(Availability.id)).all()
    duties = _plain(case.duties, ("id", "title", "confirmation", "hours_per_week"))
    a_rows = _plain(assignments, ("duty_id", "cover_person_id", "start_date", "end_date"))
    v_rows = _plain(availability, ("person_id", "spare_hours_per_week"))

    names = _names(db)
    # Display names ride along on the rows so a screen never needs the people list (which the employee
    # may not read). They are plain attributes, not columns: nothing is stored twice.
    for a in assignments:
        a.cover_person_name = names.get(a.cover_person_id, a.cover_person_id)
    for v in availability:
        v.person_name = names.get(v.person_id, v.person_id)

    findings = check_coverage(duties, a_rows, case.leave_start, case.leave_end)
    findings += check_capacity(duties, a_rows, v_rows, case.leave_start, case.leave_end, names=names)
    return {
        "case_id": case.id,
        "assignments": assignments,
        "availability": availability,
        "findings": findings,
        "can_approve": bool(assignments) and all(f["ok"] for f in findings),
        "approved": bool(assignments) and all(a.status == "approved" for a in assignments),
        "mode": assignments[-1].mode if assignments else None,
    }


def _not_approved(plan: dict) -> None:
    if plan["approved"]:
        raise ApiError(409, "plan_already_approved", "The cover plan is already approved.")


def plan_is_approved(case_id: str, db: Session) -> bool:
    """True when the case has a plan and every assignment of it is approved."""
    statuses = db.scalars(select(Assignment.status).where(Assignment.case_id == case_id)).all()
    return bool(statuses) and all(s == "approved" for s in statuses)


def ensure_plan_not_approved(case_id: str, db: Session) -> None:
    """An approved plan is locked: spare hours, duty hours and confirmations change nothing under it.

    Otherwise the plan would still read `approved` next to findings that now fail. Changes during the
    leave belong to the Hold stage, which is not built yet.
    """
    if plan_is_approved(case_id, db):
        raise ApiError(
            409,
            "plan_already_approved",
            "The cover plan is already approved, so this cannot change. Changes during the leave come with the Hold stage.",
        )


def _colleague(person_id: str, db: Session) -> User:
    person = db.get(User, person_id)
    if person is None or person.role != "colleague":
        raise ApiError(422, "unknown_person", f"{person_id} is not a colleague who can cover duties.")
    return person


@router.get("/cases/{case_id}/cover", response_model=CoverPlanOut)
def read_cover(case_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    """The cover plan and what the rules say about it. Errors: 401, 403, 404."""
    return build_plan(_case_for_reading(case_id, user, db), db)


@router.post("/cases/{case_id}/cover/propose", response_model=CoverPlanOut)
def propose(case_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    """Propose an owner for every confirmed duty. Nothing is approved here.

    Replaces any assignments that are not approved yet. Errors: 403 not the manager, 404, 409
    `nothing_to_cover` (no confirmed duty), 409 `plan_already_approved`, 422 `no_candidates`, 502 or 503
    with the gateway's own code when the AI cannot answer.
    """
    case = _case_for_manager(case_id, user, db)
    _not_approved(build_plan(case, db))

    confirmed = [d for d in case.duties if d.confirmation == "confirmed"]
    if not confirmed:
        raise ApiError(409, "nothing_to_cover", "No duty is confirmed yet, so there is nothing to cover.")

    spare = {
        a.person_id: a.spare_hours_per_week
        for a in db.scalars(select(Availability).where(Availability.case_id == case.id)).all()
    }
    colleagues = db.scalars(select(User).where(User.role == "colleague").order_by(User.id)).all()
    candidates = [Candidate(person_id=c.id, name=c.name, spare_hours_per_week=spare.get(c.id)) for c in colleagues]
    if not candidates:
        raise ApiError(422, "no_candidates", "There is no colleague who could cover.")

    refs = {f"D{i}": duty for i, duty in enumerate(confirmed, start=1)}
    try:
        proposal = propose_cover(
            [CoverDuty(ref=ref, title=d.title, hours_per_week=d.hours_per_week) for ref, d in refs.items()], candidates
        )
    except GatewayError as error:  # the real propose_cover (T12) raises this; the stand-in never does
        status = 503 if error.code in ("live_not_configured", "bad_mode") else 502
        raise ApiError(status, error.code, error.detail) from error

    for old in db.scalars(select(Assignment).where(Assignment.case_id == case.id)).all():
        db.delete(old)
    for draft in proposal.assignments:
        db.add(
            Assignment(
                id=f"asg-{secrets.token_hex(4)}",
                case_id=case.id,
                duty_id=refs[draft.duty_ref].id,
                cover_person_id=draft.cover_person_id,
                start_date=case.leave_start,  # code sets the dates, never the model
                end_date=case.leave_end,
                rationale=draft.rationale,
                status="proposed",
                mode=proposal.mode,
            )
        )
    case.stage = "cover"
    _audit(db, case, user, "cover_proposed")
    db.commit()
    return build_plan(case, db)


@router.put("/cases/{case_id}/availability", response_model=CoverPlanOut)
def record_availability(
    case_id: str, body: AvailabilityRequest, user: User = Depends(current_user), db: Session = Depends(get_db)
) -> dict:
    """The manager records how many spare hours a week a colleague has. Errors: 403, 404, 409 `plan_already_approved`, 422."""
    case = _case_for_manager(case_id, user, db)
    ensure_plan_not_approved(case.id, db)
    _colleague(body.person_id, db)
    row = db.scalars(
        select(Availability).where(Availability.case_id == case.id, Availability.person_id == body.person_id)
    ).first()
    if row is None:
        row = Availability(case_id=case.id, person_id=body.person_id, spare_hours_per_week=0, given_on=date.today())
        db.add(row)
    row.spare_hours_per_week = body.spare_hours_per_week
    row.given_on = date.today()
    _audit(db, case, user, "availability_recorded")
    db.commit()
    return build_plan(case, db)


@router.patch("/cases/{case_id}/assignments/{assignment_id}", response_model=CoverPlanOut)
def change_assignment(
    case_id: str,
    assignment_id: str,
    body: AssignmentPatch,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict:
    """The manager changes the owner or the dates of one proposed assignment; the rules re-run.

    Errors: 403, 404 `assignment_not_found`, 409 `plan_already_approved`, 422 `unknown_person`
    or `invalid_dates`.
    """
    case = _case_for_manager(case_id, user, db)
    assignment = db.get(Assignment, assignment_id)
    if assignment is None or assignment.case_id != case.id:
        raise ApiError(404, "assignment_not_found", f"There is no assignment {assignment_id} in case {case_id}.")
    if assignment.status == "approved":
        raise ApiError(409, "plan_already_approved", "The cover plan is already approved.")

    if body.cover_person_id is not None:
        assignment.cover_person_id = _colleague(body.cover_person_id, db).id
    start = body.start_date or assignment.start_date
    end = body.end_date or assignment.end_date
    if end < start:
        raise ApiError(422, "invalid_dates", "The end date cannot be before the start date.")
    if start < case.leave_start or end > case.leave_end:
        raise ApiError(422, "invalid_dates", "An assignment must stay inside the leave dates.")
    assignment.start_date, assignment.end_date = start, end
    _audit(db, case, user, "assignment_changed", duty_id=assignment.duty_id)
    db.commit()
    return build_plan(case, db)


@router.post("/cases/{case_id}/cover/approve", response_model=CoverPlanOut)
def approve(case_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    """Approve the plan, only if every rule passes (rule R9: only the manager).

    The rules re-run on the stored plan. On a failure the answer is 409 `rules_failed` with the failing
    findings, so the screen can say which duty and which day. Errors: 403, 404, 409 `plan_already_approved`.
    """
    case = _case_for_manager(case_id, user, db)
    permission = may_approve(user.id, case.manager_id)  # STUB(T13) R9; the check above already enforces it
    plan = build_plan(case, db)
    _not_approved(plan)
    failing = [f for f in plan["findings"] + [permission] if not f["ok"]]
    if not plan["assignments"]:
        raise ApiError(409, "rules_failed", "There is no cover plan to approve yet.", {"findings": []})
    if failing:
        raise ApiError(409, "rules_failed", "The plan does not pass every rule yet.", {"findings": [_json(f) for f in failing]})

    for assignment in plan["assignments"]:
        assignment.status = "approved"
    case.stage = "hold"
    _audit(db, case, user, "cover_approved")
    db.commit()
    return build_plan(case, db)


def _json(finding: dict) -> dict:
    """Dates become ISO text, so a finding can sit inside an error body."""
    return {k: (v.isoformat() if isinstance(v, date) else v) for k, v in finding.items()}


@router.get("/cases/{case_id}/audit", response_model=list[AuditEventOut])
def read_audit(case_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[dict]:
    """Every recorded decision of the case, oldest first. Only the manager of the case and HR. Errors: 403, 404."""
    case = db.get(Case, case_id)
    if case is None:
        raise ApiError(404, "case_not_found", f"There is no case {case_id}.")
    if not (user.role == "hr" or (user.role == "manager" and case.manager_id == user.id)):
        raise ApiError(403, "forbidden", "Only the manager of this case and HR can read the audit log.")
    names = _names(db)
    events = db.scalars(select(AuditEvent).where(AuditEvent.case_id == case.id).order_by(AuditEvent.id)).all()
    return [
        {
            "id": str(e.id),
            "case_id": e.case_id,
            "actor_id": e.actor_id,
            "actor_name": names.get(e.actor_id, e.actor_id),
            "action": e.action,
            "duty_id": e.duty_id,
            "at": e.at,
        }
        for e in events
    ]


@router.get("/people", response_model=list[PersonOut])
def list_people(user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[dict]:
    """Everyone, with how many duties each holds in approved plans. A count, never a score. Manager and HR only."""
    if user.role not in ("manager", "hr"):
        raise ApiError(403, "forbidden", "Only managers and HR can see the people list.")
    held: dict[str, int] = {}
    for a in db.scalars(select(Assignment).where(Assignment.status == "approved")).all():
        held[a.cover_person_id] = held.get(a.cover_person_id, 0) + 1
    people = db.scalars(select(User).order_by(User.id)).all()
    return [{"id": p.id, "name": p.name, "role": p.role, "duties_covered": held.get(p.id, 0)} for p in people]
