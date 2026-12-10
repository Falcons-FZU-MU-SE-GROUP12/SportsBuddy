"""Day 2 contract regression for ``/match/parse`` (Issue #32, B7).

The 2026-12-09 negative suite only pins *input validation*. This file pins the
response contract the front-end actually renders: every item carries a
``reason`` object, scores stay in range and ordered, ``limit`` / ``count`` agree
with ``items``, and the POST variant exposes the one-click draft.
"""

from __future__ import annotations

REASON_KEYS = {
    "sport",
    "time",
    "skill",
    "campus",
    "distance_km",
    "slots_left",
    "organizer_reliable",
    "favorite_match",
    "explanation",
}


def test_match_items_expose_reason_and_bounded_sorted_scores(client, register, make_activity):
    headers, _ = register("d2_contract_org")
    make_activity(headers, sport="羽毛球", title="契约测试羽毛球局", hours=5, capacity=6)

    resp = client.get("/match/parse", params={"q": "旗山校区想打羽毛球", "use_llm": "false"})
    assert resp.status_code == 200, resp.text
    body = resp.json()

    assert {"query", "count", "items", "parse_source", "llm_fallback"} <= set(body)
    assert body["count"] == len(body["items"]) >= 1

    scores = []
    for item in body["items"]:
        assert {"activity", "score", "reason"} <= set(item)
        assert set(item["reason"]) >= REASON_KEYS, item["reason"].keys()
        assert 0.0 <= item["score"] <= 130.0  # 权重上限：40+25+15+10+20+10+8+2
        assert isinstance(item["reason"]["explanation"], str)
        scores.append(item["score"])

    assert scores == sorted(scores, reverse=True), scores


def test_match_limit_and_count_agree_with_items(client, register, make_activity):
    headers, _ = register("d2_limit_org")
    make_activity(headers, sport="篮球", title="限流一号局", hours=6, capacity=4)
    make_activity(headers, sport="篮球", title="限流二号局", hours=10, capacity=4)

    resp = client.get("/match/parse", params={"q": "想打篮球", "use_llm": "false", "limit": 1})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert len(body["items"]) == 1
    assert body["count"] == 1


def test_match_post_returns_draft_and_rule_parse_source(client, register):
    register("d2_draft_org")
    resp = client.post(
        "/match/parse",
        json={"q": "明天下午想在旗山校区打羽毛球", "use_llm": False},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()

    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    draft = body["draft"]
    assert draft is not None
    assert draft["sport"] == "羽毛球"
    assert draft["campus"] == "旗山校区"
    assert isinstance(draft["title"], str) and draft["title"]


def test_match_query_length_bounds(client):
    too_short = client.get("/match/parse", params={"q": "球", "use_llm": "false"})
    assert too_short.status_code == 422, too_short.text

    too_long = client.get("/match/parse", params={"q": "篮" * 121, "use_llm": "false"})
    assert too_long.status_code == 422, too_long.text

    # 恰好 2 个字符是下界，必须放行
    lower = client.get("/match/parse", params={"q": "篮球", "use_llm": "false"})
    assert lower.status_code == 200, lower.text


def test_match_unknown_sport_returns_empty_list_not_error(client):
    resp = client.get("/match/parse", params={"q": "想打冰壶", "use_llm": "false"})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["count"] == 0
    assert body["items"] == []
