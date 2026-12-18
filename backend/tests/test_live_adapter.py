# FILE:        backend/tests/test_live_adapter.py
# PURPOSE:     Tests for the Groq live adapter, the live branch of get_adapter, and the .env reader. No test
#              calls a real model: the adapter gets a fake transport.
# OWNER:       Mahadi (T3). First written by Maruf on 2026-12-18.
# DEPENDS ON:  app/ai/live.py, app/ai/gateway.py, app/env_file.py
# USED BY:     CI
# STATUS:      REAL
# DATA:        Synthetic only. The key used here is a fake string.

import json
import os
import urllib.error

import pytest

from app.ai.gateway import MODE_ENV_VAR, get_adapter
from app.ai.live import GROQ_URL, GroqAdapter
from app.ai.schemas import GatewayError
from app.env_file import load_env_file


def answer(text):
    return json.dumps({"choices": [{"message": {"content": text}}]}).encode()


def test_complete_returns_the_text_and_sends_both_prompts():
    seen = {}

    def transport(url, headers, body, timeout):
        seen.update(url=url, headers=headers, body=json.loads(body))
        return answer('{"ok": true}')

    adapter = GroqAdapter("fake-key", transport=transport)
    assert adapter.complete("system words", "user words") == '{"ok": true}'
    assert adapter.mode == "live"
    assert seen["url"] == GROQ_URL
    assert seen["headers"]["Authorization"] == "Bearer fake-key"
    assert seen["headers"]["User-Agent"] and "urllib" not in seen["headers"]["User-Agent"]
    assert [m["role"] for m in seen["body"]["messages"]] == ["system", "user"]
    assert seen["body"]["response_format"] == {"type": "json_object"}


def test_think_block_is_removed_from_the_reply():
    raw = answer('<think>let me plan\nthe duties</think>{"ok": true}')
    assert GroqAdapter("fake-key", transport=lambda *a: raw).complete("s", "u") == '{"ok": true}'


def test_default_model_is_the_one_shetu_congress_uses():
    from app.ai.live import DEFAULT_MODEL

    assert DEFAULT_MODEL == "qwen/qwen3.8-27b"


def test_http_error_becomes_live_unavailable_without_leaking_the_key():
    def transport(url, headers, body, timeout):
        raise urllib.error.HTTPError(url, 401, "no", {}, None)

    with pytest.raises(GatewayError) as caught:
        GroqAdapter("fake-key", transport=transport).complete("s", "u")
    assert caught.value.code == "live_unavailable"
    assert "401" in caught.value.detail and "fake-key" not in caught.value.detail


def test_network_error_becomes_live_unavailable():
    def transport(url, headers, body, timeout):
        raise urllib.error.URLError("down")

    with pytest.raises(GatewayError) as caught:
        GroqAdapter("fake-key", transport=transport).complete("s", "u")
    assert caught.value.code == "live_unavailable"


@pytest.mark.parametrize("raw", [b"not json", json.dumps({"choices": []}).encode(), answer(""), answer("   ")])
def test_odd_answers_become_live_bad_response(raw):
    with pytest.raises(GatewayError) as caught:
        GroqAdapter("fake-key", transport=lambda *a: raw).complete("s", "u")
    assert caught.value.code == "live_bad_response"


def test_live_mode_with_a_key_gives_the_groq_adapter(monkeypatch):
    monkeypatch.setenv(MODE_ENV_VAR, "live")
    monkeypatch.setenv("GROQ_API_KEY", "fake-key")
    adapter = get_adapter()
    assert isinstance(adapter, GroqAdapter) and adapter.mode == "live"


def test_live_mode_without_a_key_is_still_refused(monkeypatch):
    monkeypatch.setenv(MODE_ENV_VAR, "live")
    monkeypatch.setenv("GROQ_API_KEY", "")
    with pytest.raises(GatewayError) as caught:
        get_adapter()
    assert caught.value.code == "live_not_configured"


def test_env_file_sets_new_variables_and_never_overrides(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("# comment\nSHETU_TEST_NEW=abc\nSHETU_TEST_OLD='from file'\n\nno equals here\n", encoding="utf-8")
    monkeypatch.delenv("SHETU_TEST_NEW", raising=False)
    monkeypatch.setenv("SHETU_TEST_OLD", "from environment")
    assert load_env_file(f) == 1
    assert os.environ["SHETU_TEST_NEW"] == "abc"
    assert os.environ["SHETU_TEST_OLD"] == "from environment"
    monkeypatch.delenv("SHETU_TEST_NEW")


def test_missing_env_file_is_fine(tmp_path):
    assert load_env_file(tmp_path / "nope.env") == 0
