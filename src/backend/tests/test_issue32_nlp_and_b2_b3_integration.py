"""Integration tests for Issue #32 (B7 NLP match) and B2/B3 (#27 #28) API flows."""

from __future__ import annotations

import io
import json
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta

import config


def _future_local_iso(days_ahead: int, hour: int) -> str:
    tz = datetime.now(UTC).astimezone().tzinfo
    now_cn = datetime.now(UTC) + timedelta(hours=8)
    target_cn = (now_cn + timedelta(days=days_ahead)).replace(
        hour=hour, minute=0, second=0, microsecond=0
    )
    target_utc = (target_cn - timedelta(hours=8)).replace(tzinfo=UTC)
    _ = tz
    return target_utc.isoformat()


def test_b7_get_and_post_match_parse_with_rule_fallback(client, register, make_activity):
    org_headers, _ = register("b7_org")
    seeker_headers, _ = register("b7_seeker")

    start_iso = _future_local_iso(1, 15)
    end_iso = _future_local_iso(1, 17)
    resp_act = client.post(
        "/activities",
        headers=org_headers,
        json={
            "title": "B7 明天下午旗山羽毛球双打",
            "sport": "羽毛球",
            "campus": "旗山校区",
            "location": "综合体育馆",
            "start_time": start_iso,
            "end_time": end_iso,
            "skill_level": "beginner",
            "capacity": 4,
        },
    )
    assert resp_act.status_code == 201, resp_act.text
    make_activity(org_headers, title="B7 篮球干扰项", sport="篮球", hours=30)

    get_resp = client.get(
        "/match/parse",
        headers=seeker_headers,
        params={"q": "明天下午想在旗山打羽球，我是新手"},
    )
    assert get_resp.status_code == 200, get_resp.text
    body = get_resp.json()

    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["query"]["sport"] == "羽毛球"
    assert body["query"]["campus"] == "旗山校区"
    assert body["query"]["skill_level"] == "beginner"
    assert body["query"]["time_hint"] == "明天下午"
    assert body["count"] == 1
    assert body["items"][0]["activity"]["title"] == "B7 明天下午旗山羽毛球双打"
    assert body["items"][0]["reason"]["explanation"]
    assert body["summary"]
    assert body["draft"]["sport"] == "羽毛球"
    assert body["draft"]["campus"] == "旗山校区"
    assert "羽毛球" in body["draft"]["title"]

    post_resp = client.post(
        "/match/parse",
        headers=seeker_headers,
        json={"q": "明天下午想在旗山打羽球，我是新手", "limit": 5, "use_llm": True},
    )
    assert post_resp.status_code == 200, post_resp.text
    post_body = post_resp.json()
    assert post_body["count"] == body["count"]
    assert post_body["items"][0]["activity"]["id"] == body["items"][0]["activity"]["id"]
    assert post_body["parse_source"] == "rule"


def test_b7_llm_timeout_falls_back_gracefully(client, register, make_activity, monkeypatch):
    org_headers, _ = register("b7_to_org")
    seeker_headers, _ = register("b7_to_seeker")
    make_activity(org_headers, title="B7 降级篮球局", sport="篮球", campus="旗山校区", hours=6)

    monkeypatch.setattr(config, "LLM_API_KEY", "sk-test-timeout")

    def boom(*_args, **_kwargs):
        raise urllib.error.URLError("simulated timeout")

    monkeypatch.setattr(urllib.request, "urlopen", boom)

    resp = client.get(
        "/match/parse",
        headers=seeker_headers,
        params={"q": "想在旗山打篮球"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "rule"
    assert body["llm_fallback"] is True
    assert body["count"] == 1
    assert body["items"][0]["activity"]["title"] == "B7 降级篮球局"


def test_b7_llm_enrichment_merges_missing_fields(client, register, make_activity, monkeypatch):
    org_headers, _ = register("b7_llm_org")
    seeker_headers, _ = register("b7_llm_seeker")
    make_activity(
        org_headers,
        title="B7 铜盘羽毛球局",
        sport="羽毛球",
        campus="铜盘校区",
        skill_level="beginner",
        hours=10,
    )

    monkeypatch.setattr(config, "LLM_API_KEY", "sk-test-ok")

    class _FakeResp:
        def __init__(self, payload: dict) -> None:
            self._buf = io.BytesIO(json.dumps(payload).encode("utf-8"))

        def read(self) -> bytes:
            return self._buf.read()

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    fake_completion = {
        "choices": [
            {
                "message": {
                    "content": json.dumps(
                        {
                            "sport": "羽毛球",
                            "campus": "铜盘校区",
                            "skill_level": "beginner",
                            "time_hint": None,
                            "explanation": "为您优先挑选铜盘校区新手羽毛球局。",
                        }
                    )
                }
            }
        ]
    }
    monkeypatch.setattr(urllib.request, "urlopen", lambda *_a, **_kw: _FakeResp(fake_completion))

    resp = client.post(
        "/match/parse",
        headers=seeker_headers,
        json={"q": "找个轻松一点的拍类运动出出汗"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["parse_source"] == "llm"
    assert body["llm_fallback"] is False
    assert body["query"]["sport"] == "羽毛球"
    assert body["query"]["campus"] == "铜盘校区"
    assert "为您优先挑选铜盘校区新手羽毛球局" in body["summary"]
    assert body["count"] == 1


def test_b7_guest_can_use_one_line_match_parse(client, register, make_activity):
    org_headers, _ = register("b7_guest_org")
    make_activity(org_headers, title="B7 访客可见篮球局", sport="篮球", hours=8)

    resp = client.get("/match/parse", params={"q": "旗山校区打篮球"})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["count"] >= 1
    assert body["items"][0]["activity"]["title"] == "B7 访客可见篮球局"


def test_b2_manage_attendance_integration_and_def04(client, register, make_activity):
    org_headers, org = register("b2_org")
    p1_headers, p1 = register("b2_p1")
    p2_headers, p2 = register("b2_p2")

    act = make_activity(org_headers, title="B2 考勤联调活动", capacity=2, hours=8)
    assert client.post(f"/activities/{act['id']}/join", headers=p1_headers).status_code == 201
    assert client.post(f"/activities/{act['id']}/join", headers=p2_headers).status_code == 201

    org_detail = client.get(f"/activities/{act['id']}", headers=org_headers).json()
    p1_detail = client.get(f"/activities/{act['id']}", headers=p1_headers).json()
    assert org_detail["checkin_code"] is not None
    assert p1_detail["checkin_code"] is None

    ck = client.post(
        f"/activities/{act['id']}/checkin",
        headers=p1_headers,
        json={"code": org_detail["checkin_code"]},
    )
    assert ck.status_code == 200, ck.text

    forbidden = client.post(
        f"/activities/{act['id']}/attendance",
        headers=p1_headers,
        json=[p1["id"]],
    )
    assert forbidden.status_code == 403

    att = client.post(
        f"/activities/{act['id']}/attendance",
        headers=org_headers,
        json=[p1["id"]],
    )
    assert att.status_code == 200, att.text
    att_body = att.json()
    assert att_body["attended"] == [p1["id"]]
    assert att_body["no_show"] == [p2["id"]]
    assert att_body["score_changes"][str(p2["id"])] == -10

    # DEF-04 guard: organizer is not auto-counted as participant or given +2 credit
    after_detail = client.get(f"/activities/{act['id']}", headers=org_headers).json()
    assert after_detail["status"] == "finished"
    assert after_detail["joined_count"] == 1
    statuses = {p["user_id"]: p["status"] for p in after_detail["participants"]}
    assert statuses == {p1["id"]: "attended", p2["id"]: "no_show"}
    assert org["id"] not in statuses
    assert client.get("/me", headers=org_headers).json()["reliability_score"] == 80

    mine = client.get("/activities/mine", headers=org_headers).json()
    finished = [item for item in mine["organized"] if item["id"] == act["id"]]
    assert finished and finished[0]["status"] == "finished"


def test_b3_my_activities_integration_with_leave_rejoin_and_cancel(
    client, register, make_activity
):
    org_headers, _ = register("b3_org")
    joiner_headers, _ = register("b3_joiner")

    org_act = make_activity(org_headers, title="B3 我发起的活动", hours=12)
    other_act = make_activity(org_headers, title="B3 我报名的活动", hours=18)

    join_resp = client.post(f"/activities/{other_act['id']}/join", headers=joiner_headers)
    assert join_resp.status_code == 201
    mine_joiner = client.get("/activities/mine", headers=joiner_headers).json()
    assert [a["id"] for a in mine_joiner["joined"]] == [other_act["id"]]
    assert mine_joiner["organized"] == []

    # Leaving removes the activity from joined; re-joining restores it
    leave_resp = client.delete(f"/activities/{other_act['id']}/join", headers=joiner_headers)
    assert leave_resp.status_code == 200
    assert client.get("/activities/mine", headers=joiner_headers).json()["joined"] == []

    rejoin_resp = client.post(f"/activities/{other_act['id']}/join", headers=joiner_headers)
    assert rejoin_resp.status_code == 201
    rejoined = client.get("/activities/mine", headers=joiner_headers).json()["joined"]
    assert [a["id"] for a in rejoined] == [other_act["id"]]

    # Cancelling updates organized status to cancelled
    cancel_resp = client.post(f"/activities/{org_act['id']}/cancel", headers=org_headers)
    assert cancel_resp.status_code == 200
    mine_org = client.get("/activities/mine", headers=org_headers).json()["organized"]
    by_id = {item["id"]: item for item in mine_org}
    assert by_id[org_act["id"]]["status"] == "cancelled"
