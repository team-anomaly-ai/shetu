# FILE:        backend/tests/test_gateway_cover.py
# PURPOSE:     Tests for `propose_cover`: the replay path and every way a cover reply is rejected.
# OWNER:       Mahadi (board row T12)
# DEPENDS ON:  app/ai/ (gateway, fixtures); eval/loader.py and app/seed.py for the duty titles.
# USED BY:     CI and local pytest runs
# STATUS:      REAL
# DATA:        Synthetic only. No reason for leave, no medical or family details, ever.
# AI NOTE:     A new seeded or synthetic-case duty needs an entry in fixtures/cover/recorded_cover.json.

import json
import re

import pytest

from app.ai.adapters import DEFAULT_COVER_FIXTURE
from app.ai.gateway import MODE_ENV_VAR, propose_cover
from app.ai.schemas import Candidate, CoverDuty, GatewayError
from app.seed import DUTIES
from eval.loader import load_all_cases

PEOPLE = [Candidate(person_id=p, name=p) for p in ("u-tania", "u-rafiq", "u-imran")]
ONE = [CoverDuty(ref="D1", title="Monthly portfolio report", hours_per_week=4)]
OK = {"duty_ref": "D1", "cover_person_id": "u-tania", "rationale": "A suggestion."}


class FakeAdapter:
    """Test double that returns a fixed raw reply."""

    mode = "replay"

    def __init__(self, raw: str) -> None:
        self.raw = raw

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        return self.raw


def every_known_title():
    seeded = [row[2] for row in DUTIES]
    cases = [d["title"] for item in load_all_cases() for d in item["answer_key"]["duties"]]
    return sorted(set(seeded + cases))


def test_every_seeded_and_synthetic_duty_has_a_recorded_suggestion(monkeypatch):
    monkeypatch.delenv(MODE_ENV_VAR, raising=False)
    duties = [CoverDuty(ref=f"D{i}", title=t) for i, t in enumerate(every_known_title(), start=1)]
    result = propose_cover(duties, PEOPLE)
    assert result.mode == "replay"
    assert [a.duty_ref for a in result.assignments] == [d.ref for d in duties]


def test_an_unknown_duty_fails_instead_of_being_invented():
    with pytest.raises(GatewayError) as caught:
        propose_cover([CoverDuty(ref="D1", title="Water the plants")], PEOPLE)
    assert caught.value.code == "replay_no_match"


@pytest.mark.parametrize(
    "assignments",
    [
        [],  # duty left without an owner
        [OK, OK],  # same duty twice
        [{**OK, "duty_ref": "D9"}],  # unknown duty
        [{**OK, "cover_person_id": "u-nusrat"}],  # the employee on leave was not offered
        [{**OK, "reason": "x"}],  # rule 5: no reason field
        [{**OK, "start_date": "2027-01-10"}],  # rule 3: code sets dates
        [{**OK, "rationale": ""}],
    ],
)
def test_bad_replies_are_rejected(assignments):
    with pytest.raises(GatewayError) as caught:
        propose_cover(ONE, PEOPLE, adapter=FakeAdapter(json.dumps({"assignments": assignments})))
    assert caught.value.code == "invalid_reply"


@pytest.mark.parametrize("duties, people", [([], PEOPLE), (ONE, [])])
def test_nothing_to_ask_is_bad_input(duties, people):
    with pytest.raises(GatewayError) as caught:
        propose_cover(duties, people)
    assert caught.value.code == "bad_input"


def test_live_mode_is_refused(monkeypatch):
    monkeypatch.setenv(MODE_ENV_VAR, "live")
    with pytest.raises(GatewayError) as caught:
        propose_cover(ONE, PEOPLE)
    assert caught.value.code == "live_not_configured"


def test_recorded_wording_is_neutral_and_has_no_reason_field():
    text = DEFAULT_COVER_FIXTURE.read_text(encoding="utf-8")
    assert not re.search(r"\b(she|her|hers|he|him|his)\b", text, re.IGNORECASE)
    assert '"reason"' not in text
