# FILE:        backend/app/ai/live.py
# PURPOSE:     The live model adapter: sends the gateway's prompts to Groq's chat API and returns the raw text.
# OWNER:       Mahadi (board row T3). First written by Maruf on 2026-12-18 once Groq was chosen as the provider.
# DEPENDS ON:  backend/app/ai/schemas.py (GatewayError). Standard library only (urllib), so no new dependency.
# USED BY:     backend/app/ai/gateway.py (get_adapter, when SHETU_AI_MODE=live); backend/tests/test_live_adapter.py
# STATUS:      REAL, but tried only against a fake transport in tests. It has not been shown to answer the
#              interview prompt well: model quality is not measured.
# DATA:        Synthetic only. The prompts carry the employee's own words and duty titles, never a reason for leave.
# SECURITY:    The API key is read from the environment (GROQ_API_KEY, normally from backend/.env, which git
#              ignores). It is never logged, never put in an error message and never returned to a browser.
# AI NOTE:     This is the only file that talks to a model provider (AGENTS.md rule 10). It does no validation:
#              gateway.py validates every reply against a Pydantic schema, exactly as for the replay adapter.
#              Raw model text is never put in an error message.

import json
import re
import urllib.error
import urllib.request
from typing import Callable, Literal

from app.ai.schemas import GatewayError

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
# The same Groq model the Shetu Congress app uses (team-anomaly-ai/shetu-congress, apps/api config).
# The first default, llama-3.3-70b-versatile, answered 404 on 2026-12-18: it is no longer served.
DEFAULT_MODEL = "qwen/qwen3.8-27b"

# AI NOTE: Qwen3 models may write their reasoning in <think>...</think> before the answer. Remove it so the
# gateway only sees the JSON.
_THINK = re.compile(r"<think>.*?</think>", re.DOTALL)
TIMEOUT_SECONDS = 30

# A transport takes (url, headers, body bytes, timeout) and returns the response body bytes. Tests pass a fake.
Transport = Callable[[str, dict[str, str], bytes, int], bytes]


def _http_post(url: str, headers: dict[str, str], body: bytes, timeout: int) -> bytes:
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (fixed https URL)
        return response.read()


class GroqAdapter:
    """Asks a Groq-hosted model and returns its raw text. `mode` is "live", so results are labelled live."""

    mode: Literal["replay", "live"] = "live"

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL, transport: Transport = _http_post) -> None:
        self._api_key = api_key
        self._model = model
        self._transport = transport

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Return the model's text reply.

        Raises GatewayError: "live_unavailable" (network error or a non-200 answer: the detail says which
        status, never the key or the reply) or "live_bad_response" (the answer had no text).
        """
        body = json.dumps(
            {
                "model": self._model,
                "temperature": 0,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
        ).encode("utf-8")
        # AI NOTE: a User-Agent is required. Without one, urllib sends "Python-urllib/3.x", which Groq's firewall
        # answers with 403 even for a valid key.
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "shetu-lab/1.0",
        }
        try:
            raw = self._transport(GROQ_URL, headers, body, TIMEOUT_SECONDS)
        except urllib.error.HTTPError as error:
            raise GatewayError("live_unavailable", f"The AI service answered with status {error.code}.") from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise GatewayError("live_unavailable", "The AI service could not be reached.") from error
        try:
            text = json.loads(raw)["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as error:
            raise GatewayError("live_bad_response", "The AI service sent an answer in an unexpected shape.") from error
        if isinstance(text, str):
            text = _THINK.sub("", text)
        if not isinstance(text, str) or not text.strip():
            raise GatewayError("live_bad_response", "The AI service sent an empty answer.")
        return text
