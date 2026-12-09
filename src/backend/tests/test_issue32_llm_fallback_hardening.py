"""Issue #32 (B7) backend hardening tests: LLM graceful fallback & parse contract.

Covers missing API key, network timeout, HTTP 500 error, and malformed JSON
responses from an upstream OpenAI-compatible endpoint, verifying every failure
falls back cleanly to the deterministic rule engine with a valid editable draft.
"""

from __future__ import annotations

import urllib.error

import config
import services


def test_b7_llm_fallback_when_api_key_missing(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "")
    resp = client.post(
        "/match/parse",
        json={"q": "今晚想在旗山校区打篮球，新手可以吗", "use_llm": True},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "篮球"
    assert body["draft"]["campus"] == "旗山校区"


def test_b7_llm_fallback_on_network_timeout(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-timeout-key")

    def _raise_timeout(*args, **kwargs):
        raise TimeoutError("simulated LLM read timeout")

    monkeypatch.setattr(services.urllib.request, "urlopen", _raise_timeout)
    resp = client.get(
        "/match/parse",
        params={"q": "明天下午想在旗山打羽球", "use_llm": "true"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "羽毛球"


def test_b7_llm_fallback_on_upstream_http_500(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-500-key")

    def _raise_http_error(*args, **kwargs):
        raise urllib.error.HTTPError(
            url="https://api.example.com/v1/chat/completions",
            code=500,
            msg="Internal Server Error",
            hdrs=None,
            fp=None,
        )

    monkeypatch.setattr(services.urllib.request, "urlopen", _raise_http_error)
    resp = client.post(
        "/match/parse",
        json={"q": "周末想在铜盘校区打乒乓球", "use_llm": True},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "乒乓球"
    assert body["draft"]["campus"] == "铜盘校区"


def test_b7_llm_fallback_on_malformed_json(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-bad-json-key")

    class _MalformedResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b"<html>bad gateway</html>"

    monkeypatch.setattr(services.urllib.request, "urlopen", lambda *a, **kw: _MalformedResponse())
    resp = client.post(
        "/match/parse",
        json={"q": "明早晨跑五公里旗山", "use_llm": True},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "跑步"
    assert body["draft"]["campus"] == "旗山校区"
