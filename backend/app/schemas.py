# FILE:        backend/app/schemas.py
# PURPOSE:     The exact JSON shapes the API accepts and returns (Pydantic models).
#              The React app (Tonni, T2) reads these shapes; they must match docs/API-CONTRACT.md.
# OWNER:       Maruf (board row T1)
# DEPENDS ON:  docs/API-CONTRACT.md sections 1 and 2
# USED BY:     app/routes/*, tests; the frontend through the JSON it receives
# STATUS:      REAL for sign-in and reading a case. Interview shapes come with T5.
# DATA:        No reason-for-leave field, and no password in any response.
# AI NOTE:     A model here is a promise to the frontend. Changing a field name or type is a
#              shared-interface change (AGENTS.md, "Changing a shared interface").

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.ai.schemas import Turn


class LoginRequest(BaseModel):
    """Body of POST /api/login. Accounts are seeded synthetic users (see app/seed.py)."""

    user_id: str
    password: str


class UserOut(BaseModel):
    """Who is signed in. Never includes the password hash."""

    model_config = ConfigDict(from_attributes=True)  # lets Pydantic read a SQLAlchemy object

    id: str
    name: str
    role: Literal["employee", "manager", "hr", "colleague"]


class DutyOut(BaseModel):
    """CONTRACT: docs/API-CONTRACT.md, "Duty"."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    case_id: str
    title: str
    evidence_type: Literal["said", "documented", "suggested"]
    quote: str | None
    source_line_id: str | None
    confirmation: Literal["pending", "confirmed", "dismissed"]
    hours_per_week: float | None


class CaseSummaryOut(BaseModel):
    """One row of the case list (GET /api/cases). CONTRACT: docs/API-CONTRACT.md, "List my cases".

    Only the names and dates a list screen needs. It has no duties; the full case has them.
    """

    id: str
    employee_id: str
    employee_name: str
    manager_id: str
    manager_name: str
    leave_start: date
    leave_end: date
    stage: Literal["map", "cover", "hold", "fit"]


class CaseOut(CaseSummaryOut):
    """CONTRACT: docs/API-CONTRACT.md, "Case": the summary plus the duties the caller may see."""

    duties: list[DutyOut]


class ErrorOut(BaseModel):
    """CONTRACT: every error the API returns has this shape: a machine code and a human sentence."""

    code: str
    detail: str


class InterviewRequest(BaseModel):
    """Body of POST /api/cases/{id}/interview/reply. CONTRACT: docs/API-CONTRACT.md.

    The browser keeps the conversation and sends all of it each time. `Turn` is the gateway's own
    shape (role "assistant" or "employee", plus text), so nothing is translated on the way in.
    The limits stop an absurdly long request from reaching the model.
    """

    turns: list[Turn] = Field(min_length=1, max_length=60)


class InterviewReplyOut(BaseModel):
    """What the interview route returns. CONTRACT: docs/API-CONTRACT.md, "Answer the interview"."""

    mode: Literal["replay", "live"]  # set by the gateway, never by the model: a replay is never shown as live
    next_question: str
    duties: list[DutyOut]  # the Role Map as it stands: every duty of the case
    downgraded: list[str]  # titles of "said" duties whose quote failed rule R1 (now shown as questions)
    fact_count: int  # how many duties count as facts under rule R2


class DecisionRequest(BaseModel):
    """Body of PATCH /api/cases/{id}/duties/{duty_id}.

    `decision` is the employee's confirm or dismiss. `hours_per_week` (added 2026-12-17, T10) lets the
    employee or the manager state how many hours a week the duty takes. Send either or both. Hours are
    only ever set by a person, never by the AI. CONTRACT: docs/API-CONTRACT.md.
    """

    decision: Literal["confirm", "dismiss"] | None = None
    hours_per_week: float | None = Field(default=None, ge=0, le=80)

    @model_validator(mode="after")
    def _something_to_change(self) -> "DecisionRequest":
        if self.decision is None and self.hours_per_week is None:
            raise ValueError("send a decision, hours_per_week, or both")
        return self


# ---- Cover plan (T10, proposed 2026-12-17). CONTRACT: docs/API-CONTRACT.md. ----


class AssignmentOut(BaseModel):
    """CONTRACT: "Assignment". `rationale` is the AI's one plain sentence; it is never a reason for leave."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    case_id: str
    duty_id: str
    cover_person_id: str
    cover_person_name: str  # display name, so a screen need not call the people list (added with T14)
    start_date: date
    end_date: date
    rationale: str
    status: Literal["proposed", "approved"]


class AvailabilityOut(BaseModel):
    """CONTRACT: "Availability"."""

    model_config = ConfigDict(from_attributes=True)

    case_id: str
    person_id: str
    person_name: str  # display name (added with T14)
    spare_hours_per_week: float
    given_on: date


class FindingOut(BaseModel):
    """CONTRACT: "Finding": the result of one rule check, passing or failing."""

    rule: Literal["R3", "R4", "R9"]
    ok: bool
    message: str
    duty_id: str | None = None
    person_id: str | None = None
    first_uncovered_date: date | None = None
    week_start: date | None = None


class CoverPlanOut(BaseModel):
    """CONTRACT: "Cover plan". `findings` are recomputed on every read; `mode` is null before the first proposal."""

    case_id: str
    assignments: list[AssignmentOut]
    availability: list[AvailabilityOut]
    findings: list[FindingOut]
    can_approve: bool
    approved: bool
    mode: Literal["replay", "live"] | None


class AvailabilityRequest(BaseModel):
    """Body of PUT /api/cases/{id}/availability."""

    person_id: str
    spare_hours_per_week: float = Field(ge=0, le=80)


class AssignmentPatch(BaseModel):
    """Body of PATCH /api/cases/{id}/assignments/{assignment_id}. Send any of the three."""

    cover_person_id: str | None = None
    start_date: date | None = None
    end_date: date | None = None


class AuditEventOut(BaseModel):
    """CONTRACT: "Audit event". Never holds interview text or any reason for leave."""

    id: str
    case_id: str
    actor_id: str
    actor_name: str
    action: str
    duty_id: str | None
    at: datetime


class PersonOut(BaseModel):
    """CONTRACT: "Person". `duties_covered` is a count, never a score or a ranking."""

    id: str
    name: str
    role: Literal["employee", "manager", "hr", "colleague"]
    duties_covered: int

