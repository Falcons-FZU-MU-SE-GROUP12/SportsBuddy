"""Beta 2026-12-09 negative cases for one-line matching (#32 / B7) and reminders (#33 / B8).

The goal is not to re-prove the happy path, but to confirm that malformed input and
boundary states neither crash the service nor silently return wrong data. Every
assertion relies on public API behaviour only.
"""

from __future__ import annotations


# --------------------------------------------------------------------------- #
# B7 GET /match/parse —— 入参边界
# --------------------------------------------------------------------------- #
def test_b7_get_missing_q_returns_422(client):
    resp = client.get("/match/parse")
    assert resp.status_code == 422, resp.text


def test_b7_get_q_too_short_returns_422(client):
    resp = client.get("/match/parse", params={"q": "打"})
    assert resp.status_code == 422, resp.text


def test_b7_get_q_too_long_returns_422(client):
    resp = client.get("/match/parse", params={"q": "球" * 121})
    assert resp.status_code == 422, resp.text


def test_b7_get_limit_out_of_range_returns_422(client):
    too_small = client.get("/match/parse", params={"q": "打篮球", "limit": 0})
    too_large = client.get("/match/parse", params={"q": "打篮球", "limit": 51})
    assert too_small.status_code == 422, too_small.text
    assert too_large.status_code == 422, too_large.text


def test_b7_unmatched_sport_does_not_crash(client, register):
    headers, _ = register("b7_neg_unmatched")
    resp = client.get(
        "/match/parse",
        headers=headers,
        params={"q": "我想去打保龄球"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["count"] >= 0
    assert body["parse_source"] == "rule"
    # 就算一个运动都没识别出来，也要给出可编辑草稿，前端不能白屏
    assert body["draft"] is not None
    assert body["draft"]["title"]


def test_b7_whitespace_query_does_not_crash(client):
    resp = client.get("/match/parse", params={"q": "  "})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert isinstance(body["items"], list)
    assert body["summary"] is not None


# --------------------------------------------------------------------------- #
# B7 POST /match/parse —— 请求体校验与降级标记
# --------------------------------------------------------------------------- #
def test_b7_post_missing_body_returns_422(client):
    resp = client.post("/match/parse", json={})
    assert resp.status_code == 422, resp.text


def test_b7_post_empty_q_returns_422(client):
    resp = client.post("/match/parse", json={"q": ""})
    assert resp.status_code == 422, resp.text


def test_b7_post_overlong_q_returns_422(client):
    resp = client.post("/match/parse", json={"q": "球" * 130})
    assert resp.status_code == 422, resp.text


def test_b7_post_use_llm_false_keeps_rule_source(client, register):
    headers, _ = register("b7_neg_rule")
    resp = client.post(
        "/match/parse",
        headers=headers,
        json={"q": "明天下午想在旗山打羽毛球", "use_llm": False},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["draft"]["sport"] == "羽毛球"


def test_b7_draft_has_editable_fields(client, register):
    headers, _ = register("b7_neg_draft")
    resp = client.get(
        "/match/parse",
        headers=headers,
        params={"q": "今晚想在铜盘校区打篮球，我是新手"},
    )
    assert resp.status_code == 200, resp.text
    draft = resp.json()["draft"]
    assert draft is not None
    for field in ("title", "sport", "campus", "skill_level", "time_hint"):
        assert field in draft, f"draft 缺少字段 {field}"


# --------------------------------------------------------------------------- #
# B8 GET /reminders —— 鉴权与返回结构
# --------------------------------------------------------------------------- #
def test_b8_reminders_requires_auth(client):
    resp = client.get("/reminders")
    assert resp.status_code == 401, resp.text


def test_b8_reminder_payload_shape(client, register, make_activity):
    org_headers, _ = register("b8_neg_org")
    joiner_headers, _ = register("b8_neg_joiner")
    act = make_activity(org_headers, title="B8 负向结构校验局", hours=6)
    assert (
        client.post(f"/activities/{act['id']}/join", headers=joiner_headers).status_code
        == 201
    )

    reminders = client.get("/reminders", headers=joiner_headers).json()
    target = [item for item in reminders if item["activity"]["id"] == act["id"]]
    assert target, "报名后应出现在提醒列表"
    item = target[0]
    assert set(item) >= {"activity", "starts_in_minutes", "message"}
    assert isinstance(item["starts_in_minutes"], int)
    assert item["starts_in_minutes"] >= 0
    assert item["message"]
