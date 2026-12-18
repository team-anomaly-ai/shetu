# 2026-12-18: T13, the cover rules in their real place

**Who:** Maruf, with an AI assistant.

**What changed.** The cover rules R3 (coverage), R4 (weekly capacity) and R9 (only the manager approves) moved from `backend/app/cover_stubs.py` to `backend/app/rules/cover.py`. The logic is the same as the stand-ins (which already followed the contract); what is new is the home, the header (owner Nazha), and `backend/tests/test_cover_rules.py` with 17 direct tests: full cover, a gap in the middle, back-to-back cover by two people, a duty nobody confirmed, overload in one week only, unknown hours, no recorded spare hours, an assignment to a dismissed duty, readable names, and R9 both ways. `routes/cover.py` and `tests/test_cover.py` import from the new place. The Cover tab label changed from "Stand-in proposal (replay)" to "Recorded suggestion (replay)", as Mahadi asked in #55.

**Why Maruf did it.** T13 was "proposed, not started" and the Sunday update needs the rules to be real. Nazha owns them from here and should read the file and tests; the Selenium cover flow of T13 is still hers.

**Tests.** `python -m pytest` passes. The frontend typecheck passes.

**Still stubbed.** Nothing in the cover plan. The AI proposal replays recorded answers.
