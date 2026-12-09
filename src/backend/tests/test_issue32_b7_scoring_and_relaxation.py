"""Issue #32 (B7) Day 2 closing tests: score_breakdown, relaxed time summary,
weight sensitivity comparisons, and LLM fallback robustness.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import config
import services

CN_TZ = timezone(timedelta(hours=8))


def _make_cn_activity(
    client,
    headers,
    *,
    title: str,
    sport: str = "羽毛球",
    campus: str = "旗山校区",
    skill_level: str = "beginner",
    capacity: int = 4,
    start_cn: datetime,
    duration_hours: int = 2,
    latitude: float | None = 26.0565,
    longitude: float | None = 119.1966,
) -> dict:
    payload: dict = {
        "title": title,
        "sport": sport,
        "campus": campus,
        "location": f"{campus}体育馆",
        "start_time": start_cn.isoformat(),
        "end_time": (start_cn + timedelta(hours=duration_hours)).isoformat(),
        "skill_level": skill_level,
        "capacity": capacity,
    }
    if latitude is not None and longitude is not None:
        payload["latitude"] = latitude
        payload["longitude"] = longitude
    resp = client.post("/activities", json=payload, headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_b7_score_breakdown_sums_to_total_score(client, register):
    org_headers, _ = register("b7_bd_org", campus="旗山校区")
    user_headers, _ = register("b7_bd_usr", campus="旗山校区")

    now_cn = datetime.now(CN_TZ)
    tomorrow_pm = (now_cn + timedelta(days=1)).replace(hour=15, minute=0, second=0, microsecond=0)
    _make_cn_activity(
        client,
        org_headers,
        title="明天下午旗山羽毛球精准局",
        sport="羽毛球",
        campus="旗山校区",
        skill_level="beginner",
        start_cn=tomorrow_pm,
    )

    resp = client.get(
        "/match/parse",
        headers=user_headers,
        params={"q": "明天下午想在旗山打羽球", "use_llm": "false"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["count"] == 1
    item = body["items"][0]
    bd = item["reason"]["score_breakdown"]

    assert set(bd) == {
        "sport",
        "time",
        "skill",
        "campus",
        "distance",
        "reliability",
        "favorite",
        "slots",
    }
    assert bd["sport"] == 40.0
    assert bd["time"] == 25.0
    assert bd["skill"] == 7.5
    assert bd["campus"] == 10.0
    assert bd["reliability"] == 8.0
    assert bd["slots"] == 2.0
    assert round(sum(bd.values()), 2) == item["score"] == 92.5
    assert item["reason"]["relaxed"] is False
    assert "已放宽时间" not in body["summary"]


def test_b7_time_relaxation_marks_relaxed_and_updates_summary(client, register):
    org_headers, _ = register("b7_rel_org", campus="旗山校区")
    user_headers, _ = register("b7_rel_usr", campus="旗山校区")

    now_cn = datetime.now(CN_TZ)
    # Schedule 3 days ahead so "今晚" strict window yields 0 matches and triggers relaxation.
    future_slot = (now_cn + timedelta(days=3)).replace(hour=10, minute=0, second=0, microsecond=0)
    _make_cn_activity(
        client,
        org_headers,
        title="三天后旗山上午篮球局",
        sport="篮球",
        campus="旗山校区",
        skill_level="beginner",
        start_cn=future_slot,
    )

    resp = client.get(
        "/match/parse",
        headers=user_headers,
        params={"q": "今晚想在旗山校区打篮球，新手可以吗", "use_llm": "false"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["count"] == 1
    item = body["items"][0]
    assert item["reason"]["relaxed"] is True
    assert item["reason"]["time"] is False
    assert item["reason"]["score_breakdown"]["time"] == 12.5
    assert "该时段无完全匹配，已放宽时间" in body["summary"]


def test_b7_sensitivity_cross_campus_weight_delta(client, register):
    org_headers, _ = register("b7_camp_org", campus="旗山校区")
    user_headers, _ = register("b7_camp_usr", campus="旗山校区")
    slot = (datetime.now(CN_TZ) + timedelta(days=2)).replace(
        hour=15, minute=0, second=0, microsecond=0
    )

    same_act = _make_cn_activity(
        client, org_headers, title="旗山同校区篮球", sport="篮球", campus="旗山校区", start_cn=slot
    )
    diff_act = _make_cn_activity(
        client, org_headers, title="铜盘跨校区篮球", sport="篮球", campus="铜盘校区", start_cn=slot
    )

    resp = client.get(
        "/match",
        headers=user_headers,
        params={"sport": "篮球", "campus": "旗山校区"},
    )
    assert resp.status_code == 200, resp.text
    by_id = {it["activity"]["id"]: it for it in resp.json()["items"]}
    same = by_id[same_act["id"]]
    diff = by_id[diff_act["id"]]

    assert same["reason"]["score_breakdown"]["campus"] == 10.0
    assert diff["reason"]["score_breakdown"]["campus"] == 0.0
    assert round(same["score"] - diff["score"], 2) == 10.0
    assert resp.json()["items"][0]["activity"]["id"] == same_act["id"]


def test_b7_sensitivity_full_vs_open_slots_weight_delta(client, register):
    org_headers, _ = register("b7_slot_org", campus="旗山校区")
    p1_headers, _ = register("b7_slot_p1", campus="旗山校区")
    p2_headers, _ = register("b7_slot_p2", campus="旗山校区")
    viewer_headers, _ = register("b7_slot_view", campus="旗山校区")
    slot = (datetime.now(CN_TZ) + timedelta(days=2)).replace(
        hour=16, minute=0, second=0, microsecond=0
    )

    open_act = _make_cn_activity(
        client, org_headers, title="有余位羽毛球", sport="羽毛球", capacity=4, start_cn=slot
    )
    full_act = _make_cn_activity(
        client, org_headers, title="满员羽毛球", sport="羽毛球", capacity=2, start_cn=slot
    )
    assert client.post(f"/activities/{full_act['id']}/join", headers=p1_headers).status_code == 201
    assert client.post(f"/activities/{full_act['id']}/join", headers=p2_headers).status_code == 201

    resp = client.get(
        "/match",
        headers=viewer_headers,
        params={"sport": "羽毛球", "campus": "旗山校区"},
    )
    assert resp.status_code == 200, resp.text
    by_id = {it["activity"]["id"]: it for it in resp.json()["items"]}
    open_item = by_id[open_act["id"]]
    full_item = by_id[full_act["id"]]

    assert open_item["reason"]["score_breakdown"]["slots"] == 2.0
    assert full_item["reason"]["score_breakdown"]["slots"] == -5.0
    assert round(open_item["score"] - full_item["score"], 2) == 7.0
    assert resp.json()["items"][0]["activity"]["id"] == open_act["id"]


def test_b7_sensitivity_distance_decay_vs_no_location(client, register):
    org_headers, _ = register("b7_dist_org", campus="旗山校区")
    user_headers, _ = register("b7_dist_usr", campus="旗山校区")
    slot = (datetime.now(CN_TZ) + timedelta(days=2)).replace(
        hour=17, minute=0, second=0, microsecond=0
    )

    near_act = _make_cn_activity(
        client,
        org_headers,
        title="近距离旗山球场",
        sport="网球",
        start_cn=slot,
        latitude=26.0565,
        longitude=119.1966,
    )
    far_act = _make_cn_activity(
        client,
        org_headers,
        title="远距离球场",
        sport="网球",
        start_cn=slot,
        latitude=26.0965,
        longitude=119.2466,
    )
    noloc_act = _make_cn_activity(
        client,
        org_headers,
        title="未标定位球场",
        sport="网球",
        start_cn=slot,
        latitude=None,
        longitude=None,
    )

    resp = client.get(
        "/match",
        headers=user_headers,
        params={
            "sport": "网球",
            "campus": "旗山校区",
            "latitude": 26.0565,
            "longitude": 119.1966,
        },
    )
    assert resp.status_code == 200, resp.text
    items = resp.json()["items"]
    by_id = {it["activity"]["id"]: it for it in items}

    assert by_id[near_act["id"]]["reason"]["score_breakdown"]["distance"] == 20.0
    assert 0.0 < by_id[far_act["id"]]["reason"]["score_breakdown"]["distance"] < 20.0
    assert by_id[noloc_act["id"]]["reason"]["score_breakdown"]["distance"] == 0.0
    assert [it["activity"]["id"] for it in items[:3]] == [
        near_act["id"],
        far_act["id"],
        noloc_act["id"],
    ]


def test_b7_llm_graceful_fallback_on_bad_json_and_timeout(client, monkeypatch):
    # Case 1: no API key -> immediate rule fallback
    monkeypatch.setattr(config, "LLM_API_KEY", "")
    r1 = client.post("/match/parse", json={"q": "明天下午想在旗山打羽球", "use_llm": True})
    assert r1.status_code == 200
    assert r1.json()["parse_source"] == "rule"
    assert r1.json()["llm_fallback"] is True

    # Case 2: configured key but upstream returns malformed JSON -> graceful fallback
    monkeypatch.setattr(config, "LLM_API_KEY", "dummy-key")

    class _BadResp:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self):
            return b"not-valid-json"

    monkeypatch.setattr(services.urllib.request, "urlopen", lambda *a, **kw: _BadResp())
    r2 = client.post("/match/parse", json={"q": "明天下午想在旗山打羽球", "use_llm": True})
    assert r2.status_code == 200
    body2 = r2.json()
    assert body2["parse_source"] == "rule"
    assert body2["llm_fallback"] is True
    assert body2["draft"]["sport"] == "羽毛球"
    assert body2["draft"]["campus"] == "旗山校区"
