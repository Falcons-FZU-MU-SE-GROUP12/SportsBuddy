"""Regression tests for B7 evening draft timing & empty-match summary wording.

Covers:
1. Querying "今晚" after 18:00 CST (e.g. 21:23 CST) still produces a draft whose
   start_time is strictly in the future and accepted by POST /activities (201).
2. Querying "今晚" near midnight (e.g. 23:30 CST) rolls end_time cleanly forward
   so end_time > start_time > now.
3. Empty-match summary copy no longer promises a non-existent in-page draft UI
   while keeping the structured `draft` field available in the JSON response.
"""

from __future__ import annotations

from datetime import UTC, datetime

import config
import services


def test_b7_tonight_draft_after_18_cst_is_future_and_postable(client, register, monkeypatch):
    org_headers, _ = register("b7_night_org")

    # 2026-12-13 21:23 CST == 2026-12-13 13:23 UTC (past the 18:00 CST window start).
    fixed_utc = datetime(2026, 12, 13, 13, 23, tzinfo=UTC)
    monkeypatch.setattr(config, "now_utc", lambda: fixed_utc)
    monkeypatch.setattr(services, "utcnow", lambda: fixed_utc.replace(tzinfo=None))

    parsed_query = services.MatchQuery(
        **services.parse_natural_language("今晚想在旗山校区打篮球", now=fixed_utc)
    )
    draft = services.build_match_draft("今晚想在旗山校区打篮球", parsed_query, now=fixed_utc)
    assert draft.start_time > fixed_utc
    assert draft.end_time > draft.start_time

    # Near midnight (23:30 CST == 15:30 UTC) also stays strictly future with 2h duration.
    late_utc = datetime(2026, 12, 13, 15, 30, tzinfo=UTC)
    late_query = services.MatchQuery(
        **services.parse_natural_language("今晚想打篮球", now=late_utc)
    )
    late_draft = services.build_match_draft("今晚想打篮球", late_query, now=late_utc)
    assert late_draft.start_time > late_utc
    assert late_draft.end_time > late_draft.start_time

    # End-to-end HTTP check: draft returned by /match/parse can be posted directly.
    parse_resp = client.post(
        "/match/parse",
        headers=org_headers,
        json={"q": "今晚想在旗山校区打网球", "use_llm": False},
    )
    assert parse_resp.status_code == 200, parse_resp.text
    http_draft = parse_resp.json()["draft"]
    create_resp = client.post(
        "/activities",
        headers=org_headers,
        json={
            "title": http_draft["title"],
            "sport": http_draft["sport"] or "网球",
            "campus": http_draft["campus"] or "旗山校区",
            "location": "网球场",
            "start_time": http_draft["start_time"],
            "end_time": http_draft["end_time"],
            "skill_level": http_draft["skill_level"],
            "capacity": 4,
        },
    )
    assert create_resp.status_code == 201, create_resp.text


def test_b7_empty_match_summary_avoids_missing_draft_ui_claim(client):
    resp = client.post(
        "/match/parse",
        json={"q": "周末想在铜盘校区打网球", "use_llm": False},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["count"] == 0
    assert body["draft"] is not None
    assert "下方发局草稿" not in body["summary"]
    assert "发起活动" in body["summary"]
