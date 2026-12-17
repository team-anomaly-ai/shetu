# FILE:        backend/tests/test_cover.py
# PURPOSE:     Tests for the cover plan routes (propose, availability, change, approve, audit, people) and
#              for the stand-in rules R3, R4, R9.
# OWNER:       Maruf (board row T11). Nazha (T13) owns the rules and will add her own tests for them.
# DEPENDS ON:  app/routes/cover.py, app/cover_stubs.py, tests/conftest.py (client, login)
# USED BY:     CI
# STATUS:      REAL for the routes. The AI proposal and the rules are stand-ins (STUB(T12), STUB(T13)), so
#              these tests prove the plumbing and the permissions, not model quality.
# DATA:        Synthetic only (case-1: Nusrat Jahan, manager Shirin Akter, colleagues Tania, Rafiq, Imran).
# AI NOTE:     Seeded spare hours for case-1: Tania 6, Rafiq 4, Imran 3. Seeded duties have unknown
#              hours on purpose, so a test must set hours before R4 can pass.

from datetime import date

from app.ai.schemas import GatewayError
from app.cover_stubs import check_capacity, check_coverage, may_approve
from tests.conftest import login

CASE = "/api/cases/case-1"


def confirm_both_duties_with_hours(client, hours=(4, 3)) -> None:
    """The employee confirms duty-1 and duty-2 and states their hours."""
    login(client, "u-nusrat")
    for duty_id, h in zip(("duty-1", "duty-2"), hours, strict=True):
        r = client.patch(f"{CASE}/duties/{duty_id}", json={"decision": "confirm", "hours_per_week": h})
        assert r.status_code == 200, r.text


def propose(client) -> dict:
    login(client, "u-shirin")
    r = client.post(f"{CASE}/cover/propose")
    assert r.status_code == 200, r.text
    return r.json()


# ---- propose ---------------------------------------------------------------------------------


def test_cannot_propose_before_any_duty_is_confirmed(client):
    login(client, "u-shirin")
    r = client.post(f"{CASE}/cover/propose")
    assert r.status_code == 409
    assert r.json()["code"] == "nothing_to_cover"


def test_proposal_covers_every_confirmed_duty_for_the_whole_leave_and_approves_nothing(client):
    confirm_both_duties_with_hours(client)
    plan = propose(client)

    assert plan["mode"] == "replay"  # a stand-in is never shown as live
    assert plan["approved"] is False
    assert {a["duty_id"] for a in plan["assignments"]} == {"duty-1", "duty-2"}
    for a in plan["assignments"]:
        assert (a["start_date"], a["end_date"]) == ("2027-01-10", "2027-06-30")  # dates are set by code
        assert a["status"] == "proposed" and a["rationale"]
    assert plan["can_approve"] is True
    assert all(a["cover_person_name"] for a in plan["assignments"])  # names ride along (T14)
    assert all(v["person_name"] for v in plan["availability"])
    assert {f["rule"] for f in plan["findings"]} == {"R3", "R4"}
    assert client.get(CASE).json()["stage"] == "cover"


def test_unconfirmed_duties_are_not_proposed(client):
    login(client, "u-nusrat")
    client.patch(f"{CASE}/duties/duty-1", json={"decision": "confirm", "hours_per_week": 2})
    plan = propose(client)
    assert [a["duty_id"] for a in plan["assignments"]] == ["duty-1"]


# ---- the rules block approval ---------------------------------------------------------------


def test_a_gap_in_coverage_blocks_approval_and_names_the_duty_and_day(client):
    confirm_both_duties_with_hours(client)
    plan = propose(client)
    first = plan["assignments"][0]
    r = client.patch(f"{CASE}/assignments/{first['id']}", json={"end_date": "2027-03-31"})
    assert r.status_code == 200 and r.json()["can_approve"] is False

    blocked = client.post(f"{CASE}/cover/approve")
    assert blocked.status_code == 409
    body = blocked.json()
    assert body["code"] == "rules_failed"
    gap = next(f for f in body["findings"] if f["rule"] == "R3")
    assert gap["duty_id"] == first["duty_id"] and gap["first_uncovered_date"] == "2027-04-01"

    # Fixing the gap makes approval possible again.
    fixed = client.patch(f"{CASE}/assignments/{first['id']}", json={"end_date": "2027-06-30"})
    assert fixed.json()["can_approve"] is True


def test_overloading_a_colleague_blocks_approval(client):
    confirm_both_duties_with_hours(client)
    plan = propose(client)
    big = next(a for a in plan["assignments"] if a["duty_id"] == "duty-1")  # 4 hours a week
    r = client.patch(f"{CASE}/assignments/{big['id']}", json={"cover_person_id": "u-imran"})  # Imran has 3 spare
    findings = [f for f in r.json()["findings"] if f["rule"] == "R4" and not f["ok"]]
    assert findings and findings[0]["person_id"] == "u-imran" and findings[0]["week_start"]
    assert client.post(f"{CASE}/cover/approve").status_code == 409


def test_unknown_hours_stay_unknown_and_block_approval_until_a_person_fills_them_in(client):
    login(client, "u-nusrat")
    for duty_id in ("duty-1", "duty-2"):
        client.patch(f"{CASE}/duties/{duty_id}", json={"decision": "confirm"})  # no hours given
    plan = propose(client)
    failing = [f for f in plan["findings"] if f["rule"] == "R4" and not f["ok"]]
    assert failing and "unknown" in failing[0]["message"]
    assert plan["can_approve"] is False

    for duty_id in ("duty-1", "duty-2"):  # the manager may state hours, too
        assert client.patch(f"{CASE}/duties/{duty_id}", json={"hours_per_week": 1}).status_code == 200
    assert client.get(f"{CASE}/cover").json()["can_approve"] is True


def test_recording_spare_hours_changes_what_rule_r4_says(client):
    confirm_both_duties_with_hours(client)
    plan = propose(client)
    holder = next(a for a in plan["assignments"] if a["duty_id"] == "duty-1")["cover_person_id"]  # holds 4 hours a week

    low = client.put(f"{CASE}/availability", json={"person_id": holder, "spare_hours_per_week": 1}).json()
    assert any(f["rule"] == "R4" and f["person_id"] == holder and not f["ok"] for f in low["findings"])
    assert low["can_approve"] is False

    high = client.put(f"{CASE}/availability", json={"person_id": holder, "spare_hours_per_week": 8}).json()
    assert all(f["ok"] for f in high["findings"] if f["person_id"] == holder)
    assert client.put(f"{CASE}/availability", json={"person_id": "u-nusrat", "spare_hours_per_week": 2}).status_code == 422


# ---- approve ----------------------------------------------------------------------------------


def test_approval_locks_the_plan_moves_the_stage_and_is_audited(client):
    confirm_both_duties_with_hours(client)
    propose(client)
    ok = client.post(f"{CASE}/cover/approve")
    assert ok.status_code == 200
    plan = ok.json()
    assert plan["approved"] is True and all(a["status"] == "approved" for a in plan["assignments"])
    assert client.get(CASE).json()["stage"] == "hold"

    assert client.post(f"{CASE}/cover/propose").json()["code"] == "plan_already_approved"
    first = plan["assignments"][0]["id"]
    assert client.patch(f"{CASE}/assignments/{first}", json={"end_date": "2027-02-01"}).status_code == 409
    assert client.post(f"{CASE}/cover/approve").status_code == 409

    audit = client.get(f"{CASE}/audit")
    assert audit.status_code == 200
    actions = [e["action"] for e in audit.json()]
    assert actions[-2:] == ["cover_proposed", "cover_approved"]
    assert "duty_confirmed" in actions and "duty_hours_set" in actions
    assert all(e["actor_name"] for e in audit.json())

    people = {p["id"]: p["duties_covered"] for p in client.get("/api/people").json()}
    assert sum(people.values()) == 2  # a count of duties held, never a score


def test_a_bad_assignment_change_is_refused(client):
    confirm_both_duties_with_hours(client)
    a = propose(client)["assignments"][0]
    r = client.patch(f"{CASE}/assignments/{a['id']}", json={"start_date": "2027-05-01", "end_date": "2027-04-01"})
    assert r.status_code == 422 and r.json()["code"] == "invalid_dates"
    assert client.patch(f"{CASE}/assignments/{a['id']}", json={"cover_person_id": "u-nusrat"}).json()["code"] == "unknown_person"
    assert client.patch(f"{CASE}/assignments/nope", json={"end_date": "2027-02-01"}).status_code == 404


# ---- review fixes (Nazha's review of #43) -----------------------------------------------------


def test_an_approved_plan_is_locked_against_changes_to_hours_and_duties(client):
    confirm_both_duties_with_hours(client)
    propose(client)
    assert client.post(f"{CASE}/cover/approve").status_code == 200

    spare = client.put(f"{CASE}/availability", json={"person_id": "u-tania", "spare_hours_per_week": 1})
    assert spare.status_code == 409 and spare.json()["code"] == "plan_already_approved"

    manager_hours = client.patch(f"{CASE}/duties/duty-1", json={"hours_per_week": 40})
    assert manager_hours.status_code == 409 and manager_hours.json()["code"] == "plan_already_approved"

    login(client, "u-nusrat")
    dismissed = client.patch(f"{CASE}/duties/duty-1", json={"decision": "dismiss"})
    assert dismissed.status_code == 409 and dismissed.json()["code"] == "plan_already_approved"

    login(client, "u-shirin")
    plan = client.get(f"{CASE}/cover").json()
    assert plan["approved"] is True and plan["can_approve"] is True  # nothing slipped under the approval


def test_dismissing_a_duty_after_the_proposal_fails_r4_instead_of_being_dropped(client):
    confirm_both_duties_with_hours(client)
    propose(client)
    login(client, "u-nusrat")
    assert client.patch(f"{CASE}/duties/duty-2", json={"decision": "dismiss"}).status_code == 200

    login(client, "u-shirin")
    plan = client.get(f"{CASE}/cover").json()
    stale = [f for f in plan["findings"] if f["rule"] == "R4" and not f["ok"] and f["duty_id"] == "duty-2"]
    assert stale and "not confirmed" in stale[0]["message"]
    assert plan["can_approve"] is False
    assert client.post(f"{CASE}/cover/approve").status_code == 409


def test_an_assignment_must_stay_inside_the_leave(client):
    confirm_both_duties_with_hours(client)
    a = propose(client)["assignments"][0]
    for body in ({"start_date": "2026-12-01"}, {"end_date": "2027-07-30"}):
        r = client.patch(f"{CASE}/assignments/{a['id']}", json=body)
        assert r.status_code == 422 and r.json()["code"] == "invalid_dates"


def test_a_gateway_failure_in_propose_becomes_502_or_503(client, monkeypatch):
    confirm_both_duties_with_hours(client)
    login(client, "u-shirin")

    def fail(code):
        def raiser(*args, **kwargs):
            raise GatewayError(code, "The AI could not answer.")

        return raiser

    monkeypatch.setattr("app.routes.cover.propose_cover", fail("invalid_reply"))
    r = client.post(f"{CASE}/cover/propose")
    assert r.status_code == 502 and r.json()["code"] == "invalid_reply"

    monkeypatch.setattr("app.routes.cover.propose_cover", fail("live_not_configured"))
    r = client.post(f"{CASE}/cover/propose")
    assert r.status_code == 503 and r.json()["code"] == "live_not_configured"
    assert client.get(CASE).json()["stage"] == "map"  # a failed proposal changes nothing


# ---- permissions (SECURITY) -------------------------------------------------------------------


def test_only_the_manager_of_the_case_changes_the_plan(client):
    confirm_both_duties_with_hours(client)
    propose(client)
    for user in ("u-nusrat", "u-farhana", "u-tania", "u-sabbir"):
        login(client, user)
        assert client.post(f"{CASE}/cover/propose").status_code == 403, user
        assert client.post(f"{CASE}/cover/approve").status_code == 403, user
        assert client.put(f"{CASE}/availability", json={"person_id": "u-tania", "spare_hours_per_week": 1}).status_code == 403, user


def test_who_may_read_the_plan_the_audit_log_and_the_people_list(client):
    login(client, "u-nusrat")
    assert client.get(f"{CASE}/cover").status_code == 200
    assert client.get(f"{CASE}/audit").status_code == 403
    assert client.get("/api/people").status_code == 403
    login(client, "u-farhana")  # HR reads everything but approves nothing
    assert client.get(f"{CASE}/cover").status_code == 200
    assert client.get(f"{CASE}/audit").status_code == 200
    assert client.get("/api/people").status_code == 200
    login(client, "u-tania")  # a cover colleague still gets 403 on a case
    assert client.get(f"{CASE}/cover").status_code == 403
    login(client, "u-sabbir")  # another employee cannot read this case's plan
    assert client.get(f"{CASE}/cover").status_code == 403
    client.post("/api/logout")
    assert client.get(f"{CASE}/cover").status_code == 401


def test_a_decision_is_still_the_employees_alone_but_hours_need_a_body(client):
    login(client, "u-shirin")
    assert client.patch(f"{CASE}/duties/duty-1", json={"decision": "confirm"}).status_code == 403
    assert client.patch(f"{CASE}/duties/duty-1", json={}).status_code == 422
    assert client.patch(f"{CASE}/duties/duty-1", json={"hours_per_week": -1}).status_code == 422
    login(client, "u-tania")
    assert client.patch(f"{CASE}/duties/duty-1", json={"hours_per_week": 2}).status_code == 403


# ---- the stand-in rules on their own ----------------------------------------------------------


D = [{"id": "d1", "title": "Report", "confirmation": "confirmed", "hours_per_week": 4.0}]
START, END = date(2027, 1, 10), date(2027, 1, 20)


def span(start, end, person="p1"):
    return {"duty_id": "d1", "cover_person_id": person, "start_date": start, "end_date": end}


def test_r3_boundaries_first_day_last_day_and_a_one_day_gap():
    assert check_coverage(D, [span(START, END)], START, END)[0]["ok"]
    late = check_coverage(D, [span(date(2027, 1, 11), END)], START, END)[0]
    assert not late["ok"] and late["first_uncovered_date"] == START
    early = check_coverage(D, [span(START, date(2027, 1, 19))], START, END)[0]
    assert not early["ok"] and early["first_uncovered_date"] == END
    gap = check_coverage(D, [span(START, date(2027, 1, 14)), span(date(2027, 1, 16), END)], START, END)[0]
    assert not gap["ok"] and gap["first_uncovered_date"] == date(2027, 1, 15)
    two = check_coverage(D, [span(START, date(2027, 1, 14)), span(date(2027, 1, 15), END, "p2")], START, END)[0]
    assert two["ok"]  # handed from one colleague to another with no gap


def test_r3_ignores_duties_nobody_confirmed():
    pending = [{**D[0], "confirmation": "pending"}]
    assert check_coverage(pending, [], START, END) == []


def test_r4_is_checked_week_by_week_and_unknown_stays_unknown():
    spare = [{"person_id": "p1", "spare_hours_per_week": 4.0}]
    assert check_capacity(D, [span(START, END)], spare, START, END)[0]["ok"]  # exactly 4 of 4 is allowed
    assert not check_capacity(D, [span(START, END)], [{"person_id": "p1", "spare_hours_per_week": 3.9}], START, END)[0]["ok"]
    assert not check_capacity(D, [span(START, END)], [], START, END)[0]["ok"]  # no recorded hours
    unknown = [{**D[0], "hours_per_week": None}]
    assert not check_capacity(unknown, [span(START, END)], spare, START, END)[0]["ok"]


def test_r9_only_the_manager_approves():
    assert may_approve("u-shirin", "u-shirin")["ok"]
    assert not may_approve("u-farhana", "u-shirin")["ok"]


def test_r4_fails_for_an_assignment_to_a_duty_that_is_no_longer_confirmed():
    duties = [
        {"id": "d1", "title": "Report", "confirmation": "confirmed", "hours_per_week": 4.0},
        {"id": "d2", "title": "Payroll", "confirmation": "dismissed", "hours_per_week": 9.0},
    ]
    assignments = [
        {"duty_id": "d1", "cover_person_id": "p1", "start_date": START, "end_date": END},
        {"duty_id": "d2", "cover_person_id": "p1", "start_date": START, "end_date": END},
    ]
    spare = [{"person_id": "p1", "spare_hours_per_week": 4.0}]
    findings = check_capacity(duties, assignments, spare, START, END)
    stale = [f for f in findings if f["duty_id"] == "d2"]
    assert stale and not stale[0]["ok"] and stale[0]["rule"] == "R4"
    # The dismissed duty's 9 hours are not counted: p1 still fits the 4 hours of the confirmed duty.
    assert any(f["person_id"] == "p1" and f["ok"] and f["duty_id"] is None for f in findings)
