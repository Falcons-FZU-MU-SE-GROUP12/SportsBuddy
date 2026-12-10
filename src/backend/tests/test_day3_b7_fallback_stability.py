"""Day 3 stability regression tests for Issue #32 (B7) LLM fallback & parse resilience.

Verifies edge-case upstream responses beyond basic timeout/500: non-object JSON
payloads, missing OpenAI `choices` envelopes, out-of-whitelist hallucinated
fields, URLError connection failures, and repeated deterministic invocations.
"""

from __future__ import annotations

import io
import json
import urllib.error

import config
import services


class _BytesResp:
    def __init__(self, raw: bytes) -> None:
        self._buf = io.BytesIO(raw)

    def read(self) -> bytes:
        return self._buf.read()

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


def test_b7_fallback_when_llm_returns_non_dict_json_array(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-array-key")
    payload = {"choices": [{"message": {"content": json.dumps(["篮球", "旗山校区"])}}]}
    monkeypatch.setattr(
        services.urllib.request,
        "urlopen",
        lambda *_a, **_kw: _BytesResp(json.dumps(payload).encode("utf-8")),
    )

    resp = client.post(
        "/match/parse",
        json={"q": "今晚想在旗山校区打篮球", "use_llm": True},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "篮球"
    assert body["draft"]["campus"] == "旗山校区"


def test_b7_fallback_when_llm_response_missing_choices_key(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-missing-choices")
    payload = {"error": {"message": "upstream rate limit exceeded"}}
    monkeypatch.setattr(
        services.urllib.request,
        "urlopen",
        lambda *_a, **_kw: _BytesResp(json.dumps(payload).encode("utf-8")),
    )

    resp = client.get(
        "/match/parse",
        params={"q": "明晚铜盘校区打羽毛球新手", "use_llm": "true"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "羽毛球"
    assert body["draft"]["campus"] == "铜盘校区"
    assert body["draft"]["skill_level"] == "beginner"


def test_b7_llm_hallucinated_values_are_sanitized_without_crashing(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-hallucination")
    payload = {
        "choices": [
            {
                "message": {
                    "content": json.dumps(
                        {
                            "sport": "冰球",
                            "campus": "火星校区",
                            "skill_level": "god_mode",
                            "time_hint": "下个世纪",
                            "explanation": "幻觉值测试",
                        }
                    )
                }
            }
        ]
    }
    monkeypatch.setattr(
        services.urllib.request,
        "urlopen",
        lambda *_a, **_kw: _BytesResp(json.dumps(payload).encode("utf-8")),
    )

    resp = client.post(
        "/match/parse",
        json={"q": "周末在旗山校区打网球", "use_llm": True},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["query"]["sport"] == "网球"
    assert body["query"]["campus"] == "旗山校区"
    assert body["draft"]["sport"] == "网球"
    assert body["draft"]["campus"] == "旗山校区"
    assert body["draft"]["skill_level"] == "any"


def test_b7_fallback_when_llm_connection_refused_urlerror(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-refused")

    def _raise_urlerror(*_args, **_kwargs):
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(services.urllib.request, "urlopen", _raise_urlerror)

    resp = client.post(
        "/match/parse",
        json={"q": "后天下午怡山校区撸铁熟练", "use_llm": True},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["draft"]["sport"] == "健身"
    assert body["draft"]["campus"] == "怡山校区"
    assert body["draft"]["skill_level"] == "advanced"


def test_b7_repeated_fallback_calls_are_deterministic_and_stable(client, monkeypatch):
    monkeypatch.setattr(config, "LLM_API_KEY", "")
    query = "明天下午想在旗山校区打乒乓球，新手"
    snapshots = []

    for idx in range(10):
        if idx % 2 == 0:
            resp = client.get(
                "/match/parse",
                params={"q": query, "use_llm": "true" if idx % 4 == 0 else "false"},
            )
        else:
            resp = client.post(
                "/match/parse",
                json={"q": query, "use_llm": idx % 3 == 0},
            )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["parse_source"] == "rule"
        assert body["summary"]
        snapshots.append(
            (
                body["query"]["sport"],
                body["query"]["campus"],
                body["query"]["skill_level"],
                body["query"]["time_hint"],
                body["draft"]["title"],
            )
        )

    assert len(set(snapshots)) == 1
    assert snapshots[0][:4] == ("乒乓球", "旗山校区", "beginner", "明天下午")
