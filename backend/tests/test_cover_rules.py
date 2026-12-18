# FILE:        backend/tests/test_cover_rules.py
# PURPOSE:     Unit tests for the cover rules R3 (coverage), R4 (capacity) and R9 (only the manager approves),
#              called directly with plain dicts and dates, so each edge case is one short test.
# OWNER:       Nazha (board row T13). First written by Maruf on 2026-12-18; Nazha reviews and extends it.
# DEPENDS ON:  app/rules/cover.py
# USED BY:     CI
# STATUS:      REAL
# DATA:        Synthetic only.
# AI NOTE:     Dates: the leave in these tests is Monday 1 June to Sunday 14 June 2026 (two full weeks).

from datetime import date

from app.rules.cover import check_capacity, check_coverage, may_approve

START, END = date(2026, 6, 1), date(2026, 6, 14)


def duty(id_, hours=4, confirmation="confirmed"):
    return {"id": id_, "title": f"Duty {id_}", "hours_per_week": hours, "confirmation": confirmation}


def assign(duty_id, person, start=START, end=END):
    return {"duty_id": duty_id, "cover_person_id": person, "start_date": start, "end_date": end}


# ---------------------------------------------------------------- R3


def test_r3_full_cover_passes():
    findings = check_coverage([duty("a")], [assign("a", "p1")], START, END)
    assert len(findings) == 1 and findings[0]["ok"] and findings[0]["rule"] == "R3"


def test_r3_no_assignment_fails_from_the_first_day():
    f = check_coverage([duty("a")], [], START, END)[0]
    assert not f["ok"] and f["first_uncovered_date"] == START


def test_r3_gap_in_the_middle_names_the_first_uncovered_day():
    parts = [assign("a", "p1", START, date(2026, 6, 5)), assign("a", "p2", date(2026, 6, 8), END)]
    f = check_coverage([duty("a")], parts, START, END)[0]
    assert not f["ok"] and f["first_uncovered_date"] == date(2026, 6, 6)


def test_r3_two_people_back_to_back_is_full_cover():
    parts = [assign("a", "p1", START, date(2026, 6, 7)), assign("a", "p2", date(2026, 6, 8), END)]
    assert check_coverage([duty("a")], parts, START, END)[0]["ok"]


def test_r3_ends_early_fails_on_the_day_after():
    f = check_coverage([duty("a")], [assign("a", "p1", START, date(2026, 6, 10))], START, END)[0]
    assert not f["ok"] and f["first_uncovered_date"] == date(2026, 6, 11)


def test_r3_ignores_duties_nobody_confirmed():
    findings = check_coverage([duty("a", confirmation="suggested"), duty("b", confirmation="dismissed")], [], START, END)
    assert findings == []


# ---------------------------------------------------------------- R4


def test_r4_within_spare_hours_passes():
    f = check_capacity([duty("a", 4)], [assign("a", "p1")], [{"person_id": "p1", "spare_hours_per_week": 6}], START, END)
    assert len(f) == 1 and f[0]["ok"]


def test_r4_two_duties_add_up_week_by_week():
    duties = [duty("a", 4), duty("b", 3)]
    parts = [assign("a", "p1"), assign("b", "p1")]
    f = check_capacity(duties, parts, [{"person_id": "p1", "spare_hours_per_week": 6}], START, END)[0]
    assert not f["ok"] and f["week_start"] == START  # 7 hours against 6


def test_r4_overload_only_in_one_week_is_found_in_that_week():
    duties = [duty("a", 4), duty("b", 3)]
    parts = [assign("a", "p1"), assign("b", "p1", date(2026, 6, 8), END)]
    f = check_capacity(duties, parts, [{"person_id": "p1", "spare_hours_per_week": 6}], START, END)[0]
    assert not f["ok"] and f["week_start"] == date(2026, 6, 8)


def test_r4_unknown_duty_hours_fail_and_say_so():
    f = check_capacity([duty("a", None)], [assign("a", "p1")], [{"person_id": "p1", "spare_hours_per_week": 6}], START, END)[0]
    assert not f["ok"] and "unknown" in f["message"] and f["duty_id"] == "a"


def test_r4_no_recorded_spare_hours_fails_and_says_so():
    f = check_capacity([duty("a", 2)], [assign("a", "p1")], [], START, END)[0]
    assert not f["ok"] and f["person_id"] == "p1" and "No spare hours" in f["message"]


def test_r4_assignment_to_a_dismissed_duty_fails_and_is_not_counted():
    duties = [duty("a", 4), duty("b", 5, confirmation="dismissed")]
    parts = [assign("a", "p1"), assign("b", "p1")]
    findings = check_capacity(duties, parts, [{"person_id": "p1", "spare_hours_per_week": 6}], START, END)
    stale = [f for f in findings if f["duty_id"] == "b"]
    assert len(stale) == 1 and not stale[0]["ok"]
    assert [f for f in findings if f["person_id"] == "p1" and f["ok"]]  # the 5 hours were not counted


def test_r4_names_make_the_message_readable():
    f = check_capacity([duty("a", 9)], [assign("a", "p1")], [{"person_id": "p1", "spare_hours_per_week": 6}], START, END, {"p1": "Tania"})[0]
    assert "Tania" in f["message"]


# ---------------------------------------------------------------- R9


def test_r9_the_manager_may_approve():
    f = may_approve("u-shirin", "u-shirin")
    assert f["ok"] and f["rule"] == "R9"


def test_r9_anyone_else_may_not():
    f = may_approve("u-nusrat", "u-shirin")
    assert not f["ok"]
