"""Beta Sprint tests for credit logs (GET /me/credit-logs) and user stats (GET /me/stats)."""

from __future__ import annotations

import config


def _checkin(client, make_activity, org_headers, p_headers, title: str, hours: float = 24):
    activity = make_activity(org_headers, title=title, hours=hours)
    joined = client.post(f"/activities/{activity['id']}/join", headers=p_headers)
    assert joined.status_code == 201, joined.text
    code = client.get(f"/activities/{activity['id']}", headers=org_headers).json()["checkin_code"]
    checked = client.post(
        f"/activities/{activity['id']}/checkin", headers=p_headers, json={"code": code}
    )
    assert checked.status_code == 200, checked.text
    return activity


def test_version_and_root_manifest_expose_beta_endpoints(client):
    assert config.APP_VERSION == "0.2.0-beta"

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["version"] == "0.2.0-beta"

    root = client.get("/")
    assert root.status_code == 200
    body = root.json()
    assert body["version"] == "0.2.0-beta"
    flat_endpoints = [ep for group in body["endpoints"].values() for ep in group]
    assert any("/me/credit-logs" in ep for ep in flat_endpoints)
    assert any("/me/stats" in ep for ep in flat_endpoints)
    assert any("/reminders" in ep for ep in flat_endpoints)


def test_credit_logs_and_stats_require_auth(client):
    assert client.get("/me/credit-logs").status_code == 401
    assert client.get("/me/stats").status_code == 401


def test_register_creates_initial_credit_log(client, register):
    headers, _ = register("beta_init")
    resp = client.get("/me/credit-logs", headers=headers)
    assert resp.status_code == 200
    logs = resp.json()
    assert len(logs) == 1
    assert logs[0]["event_type"] == "initial"
    assert logs[0]["delta"] == 0
    assert logs[0]["score_after"] == 80
    assert logs[0]["activity_id"] is None
    assert logs[0]["reason"] == "新用户初始信用分"


def test_checkin_records_positive_credit_log_ordered_newest_first(
    client, register, make_activity
):
    org_headers, _ = register("beta_ck_org")
    p_headers, _ = register("beta_ck_p")

    activity = _checkin(client, make_activity, org_headers, p_headers, "周五羽毛球")
    logs = client.get("/me/credit-logs", headers=p_headers).json()
    assert len(logs) == 2
    assert logs[0]["event_type"] == "checkin"
    assert logs[0]["delta"] == 2
    assert logs[0]["score_after"] == 82
    assert logs[0]["activity_id"] == activity["id"]
    assert "周五羽毛球" in logs[0]["reason"]
    assert logs[1]["event_type"] == "initial"


def test_early_cancel_does_not_add_credit_log(client, register, make_activity):
    org_headers, _ = register("beta_ec_org")
    p_headers, _ = register("beta_ec_p")
    activity = make_activity(org_headers, title="提前取消局", hours=48)

    client.post(f"/activities/{activity['id']}/join", headers=p_headers)
    left = client.delete(f"/activities/{activity['id']}/join", headers=p_headers)
    assert left.status_code == 200
    assert left.json()["is_late_cancel"] is False

    logs = client.get("/me/credit-logs", headers=p_headers).json()
    assert [log["event_type"] for log in logs] == ["initial"]


def test_late_cancel_records_negative_credit_log(client, register, make_activity):
    org_headers, _ = register("beta_lc_org")
    p_headers, _ = register("beta_lc_p")
    activity = make_activity(org_headers, title="临近取消局", hours=0.5, duration_hours=1)

    client.post(f"/activities/{activity['id']}/join", headers=p_headers)
    left = client.delete(f"/activities/{activity['id']}/join", headers=p_headers)
    assert left.status_code == 200
    assert left.json()["is_late_cancel"] is True

    logs = client.get("/me/credit-logs", headers=p_headers).json()
    assert logs[0]["event_type"] == "late_cancel"
    assert logs[0]["delta"] == -2
    assert logs[0]["score_after"] == 78
    assert logs[0]["activity_id"] == activity["id"]
    assert "临近取消局" in logs[0]["reason"]


def test_revoke_checkin_records_credit_log(client, register, make_activity):
    org_headers, _ = register("beta_rc_org")
    p_headers, _ = register("beta_rc_p")
    activity = _checkin(client, make_activity, org_headers, p_headers, "撤销签到局", hours=24)

    left = client.delete(f"/activities/{activity['id']}/join", headers=p_headers)
    assert left.status_code == 200

    logs = client.get("/me/credit-logs", headers=p_headers).json()
    assert [log["event_type"] for log in logs] == ["revoke_checkin", "checkin", "initial"]
    assert logs[0]["delta"] == -2
    assert logs[0]["score_after"] == 80
    assert logs[0]["activity_id"] == activity["id"]


def test_attendance_logs_no_show_and_avoids_double_logging_checked_in_player(
    client, register, make_activity
):
    org_headers, _ = register("beta_att_org")
    a_headers, a = register("beta_att_a")
    b_headers, b = register("beta_att_b")
    c_headers, _c = register("beta_att_c")

    activity = make_activity(org_headers, title="周末考勤局", capacity=6)
    for headers in (a_headers, b_headers, c_headers):
        assert client.post(f"/activities/{activity['id']}/join", headers=headers).status_code == 201

    # Player A checks in ahead of time; B does not check in but is confirmed attended; C flakes.
    code = client.get(f"/activities/{activity['id']}", headers=org_headers).json()["checkin_code"]
    assert (
        client.post(
            f"/activities/{activity['id']}/checkin", headers=a_headers, json={"code": code}
        ).status_code
        == 200
    )

    resp = client.post(
        f"/activities/{activity['id']}/attendance",
        headers=org_headers,
        json=[a["id"], b["id"]],
    )
    assert resp.status_code == 200

    a_logs = client.get("/me/credit-logs", headers=a_headers).json()
    assert [log["event_type"] for log in a_logs] == ["checkin", "initial"]
    assert a_logs[0]["score_after"] == 82

    b_logs = client.get("/me/credit-logs", headers=b_headers).json()
    assert [log["event_type"] for log in b_logs] == ["checkin", "initial"]
    assert b_logs[0]["delta"] == 2
    assert b_logs[0]["score_after"] == 82

    c_logs = client.get("/me/credit-logs", headers=c_headers).json()
    assert [log["event_type"] for log in c_logs] == ["no_show", "initial"]
    assert c_logs[0]["delta"] == -10
    assert c_logs[0]["score_after"] == 70
    assert c_logs[0]["activity_id"] == activity["id"]
    assert "周末考勤局" in c_logs[0]["reason"]


def test_credit_logs_limit_and_user_isolation(client, register, make_activity):
    org_headers, _ = register("beta_lim_org")
    p1_headers, _ = register("beta_lim_p1")
    p2_headers, _ = register("beta_lim_p2")

    for i in range(3):
        _checkin(client, make_activity, org_headers, p1_headers, f"连续签到局 {i}")

    limited = client.get("/me/credit-logs", headers=p1_headers, params={"limit": 2})
    assert limited.status_code == 200
    assert len(limited.json()) == 2
    assert limited.json()[0]["score_after"] == 86
    assert limited.json()[1]["score_after"] == 84

    assert client.get("/me/credit-logs", headers=p1_headers, params={"limit": 0}).status_code == 422
    assert (
        client.get("/me/credit-logs", headers=p1_headers, params={"limit": 201}).status_code == 422
    )

    p2_logs = client.get("/me/credit-logs", headers=p2_headers).json()
    assert len(p2_logs) == 1
    assert p2_logs[0]["event_type"] == "initial"


def test_stats_for_fresh_user(client, register):
    headers, _ = register("beta_stats_fresh")
    resp = client.get("/me/stats", headers=headers)
    assert resp.status_code == 200
    stats = resp.json()
    assert stats == {
        "organized_count": 0,
        "joined_count": 0,
        "completed_count": 0,
        "no_show_count": 0,
        "attendance_rate": 100.0,
        "review_average": None,
        "review_count": 0,
        "reliability_score": 80,
        "upcoming_reminders_count": 0,
        "sport_breakdown": [],
    }


def test_stats_aggregates_counts_attendance_reviews_reminders_and_breakdown(
    client, register, make_activity
):
    org_headers, _org = register("beta_st_org")
    user_headers, user = register("beta_st_user")

    # User organises 2 upcoming basketball games.
    make_activity(user_headers, sport="篮球", title="自发篮球 1", hours=12)
    make_activity(user_headers, sport="篮球", title="自发篮球 2", hours=24)

    # User joins 1 badminton game (attends and receives a 5-star review).
    att_act = make_activity(org_headers, sport="羽毛球", title="到场羽毛球", hours=18)
    client.post(f"/activities/{att_act['id']}/join", headers=user_headers)
    client.post(f"/activities/{att_act['id']}/attendance", headers=org_headers, json=[user["id"]])
    client.post(
        f"/activities/{att_act['id']}/reviews",
        headers=org_headers,
        json={"reviewee_id": user["id"], "score": 5, "tags": ["准时"]},
    )

    # User joins 1 basketball game and no-shows.
    ns_act = make_activity(org_headers, sport="篮球", title="爽约篮球", hours=30)
    client.post(f"/activities/{ns_act['id']}/join", headers=user_headers)
    client.post(f"/activities/{ns_act['id']}/attendance", headers=org_headers, json=[])

    # User joins 1 running game and cancels early (excluded from joined & breakdown).
    cancel_act = make_activity(org_headers, sport="跑步", title="取消跑步", hours=40)
    client.post(f"/activities/{cancel_act['id']}/join", headers=user_headers)
    client.delete(f"/activities/{cancel_act['id']}/join", headers=user_headers)

    stats = client.get("/me/stats", headers=user_headers).json()
    assert stats["organized_count"] == 2
    assert stats["joined_count"] == 2  # att_act + ns_act (cancelled excluded)
    assert stats["completed_count"] == 1
    assert stats["no_show_count"] == 1
    assert stats["attendance_rate"] == 50.0
    assert stats["review_average"] == 5.0
    assert stats["review_count"] == 1
    assert stats["reliability_score"] == 72  # 80 + 2 - 10
    # Upcoming reminders exclude cancelled and already-finished activities (#33):
    # only the 2 organised upcoming basketball games remain active.
    assert stats["upcoming_reminders_count"] == 2
    assert stats["sport_breakdown"] == [
        {"sport": "篮球", "count": 3},
        {"sport": "羽毛球", "count": 1},
    ]


def test_stats_excludes_cancelled_registration_from_joined_and_reminders(
    client, register, make_activity
):
    org_headers, _ = register("beta_st_corg")
    user_headers, _ = register("beta_st_cuser")
    activity = make_activity(org_headers, sport="羽毛球", title="即将取消局", hours=36)

    client.post(f"/activities/{activity['id']}/join", headers=user_headers)
    before = client.get("/me/stats", headers=user_headers).json()
    assert before["joined_count"] == 1
    assert before["upcoming_reminders_count"] == 1
    assert before["sport_breakdown"] == [{"sport": "羽毛球", "count": 1}]

    client.delete(f"/activities/{activity['id']}/join", headers=user_headers)
    after = client.get("/me/stats", headers=user_headers).json()
    assert after["joined_count"] == 0
    assert after["upcoming_reminders_count"] == 0
    assert after["sport_breakdown"] == []
