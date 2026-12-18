# 2026-12-18: live AI with Groq

**Who:** Maruf, with an AI assistant.

**What changed.** `backend/app/ai/live.py` has `GroqAdapter`: it sends the gateway's two prompts to Groq's chat API (standard library `urllib`, no new dependency) and returns the raw text. `get_adapter` returns it when `SHETU_AI_MODE=live` and `GROQ_API_KEY` is set; without a key it still raises `live_not_configured`. `backend/app/env_file.py` reads `backend/.env` into the environment once, at import of `app/config.py`, and never overrides a variable that is already set. `backend/.env.example` is the template. The gateway still validates every reply against its Pydantic schema, so a live reply is held to the same checks as a recorded one, and the result says `mode: "live"`.

**Tests.** 12 new tests with a fake transport (text and both prompts sent, HTTP error, network error, odd answers, live with and without a key, the `.env` reader). `conftest.py` forces replay and an empty key, so no test calls a real model even if a developer's `.env` says live. 162 tests pass from the repository root.

**Not done.** The assistant could not read `backend/.env` and did not call the real service, so the live path is untested against Groq. Maruf tries it by hand: set the key and `SHETU_AI_MODE=live`, restart, run the interview. Model quality is unmeasured.
