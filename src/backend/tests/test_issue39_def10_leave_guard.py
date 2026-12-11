"""Regression tests for DEF-10 / Issue #39: guard leave_activity against finished,
cancelled, and already-started activities (HTTP 409, no credit deduction).
"""

from __future__ import annotations

from datetime import timedelta

import services


def test_def10_leave_finished_activity_returns_409_without_penalty_or_removal(
    client, register, make_activity, monkeypatch
):
    """Exact Issue #39 repro: checked-in user (82) cannot cancel after activity ends."""
    org_headers, _ = register("def10_fin_org")
    p_headers, p_user = register("def10_fin_user")

    act = make_activity(org_headers, title="DEF-10 已结束活动", hours=1, duration_hours=2)
    assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
    code = client.get(f"/activities/{act['id']}", headers=org_headers).json()["checkin_code"]
    assert (
        client.post(
            f"/activities/{act['id']}/checkin", headers=p_headers, json={"code": code}
        ).status_code
        == 200
    )
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 82
    logs_before = client.get("/me/credit-logs", headers=p_headers).json()

    # Advance clock by 5 hours -> activity is now finished (started 4h ago, ended 2h ago).
    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=5))

    leave_resp = client.delete(f"/activities/{act['id']}/join", headers=p_headers)
    assert leave_resp.status_code == 409, leave_resp.text
    assert "已结束" in leave_resp.json()["detail"]

    # Credit score, credit logs, and participant roster remain untouched.
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 82
    assert len(client.get("/me/credit-logs", headers=p_headers).json()) == len(logs_before)
    detail = client.get(f"/activities/{act['id']}", headers=org_headers).json()
    assert detail["status"] == "finished"
    assert detail["joined_count"] == 1
    assert [p["user_id"] for p in detail["participants"]] == [p_user["id"]]
    assert detail["participants"][0]["status"] == "checked_in"


def test_def10_leave_finished_via_attendance_returns_409_without_penalty(
    client, register, make_activity
):
    org_headers, _ = register("def10_att_org")
    p_headers, p_user = register("def10_att_user")

    act = make_activity(org_headers, title="DEF-10 考勤完赛活动", hours=6)
    assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
    att = client.post(
        f"/activities/{act['id']}/attendance", headers=org_headers, json=[p_user["id"]]
    )
    assert att.status_code == 200, att.text
    score_after_att = client.get("/me", headers=p_headers).json()["reliability_score"]
    logs_after_att = len(client.get("/me/credit-logs", headers=p_headers).json())

    leave_resp = client.delete(f"/activities/{act['id']}/join", headers=p_headers)
    assert leave_resp.status_code == 409, leave_resp.text
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == score_after_att
    assert len(client.get("/me/credit-logs", headers=p_headers).json()) == logs_after_att


def test_def10_leave_cancelled_activity_returns_409_without_penalty(
    client, register, make_activity
):
    org_headers, _ = register("def10_can_org")
    p_headers, _ = register("def10_can_user")

    act = make_activity(org_headers, title="DEF-10 已取消活动", hours=1)
    assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
    assert client.post(f"/activities/{act['id']}/cancel", headers=org_headers).status_code == 200

    logs_before = len(client.get("/me/credit-logs", headers=p_headers).json())
    leave_resp = client.delete(f"/activities/{act['id']}/join", headers=p_headers)
    assert leave_resp.status_code == 409, leave_resp.text
    assert "已取消" in leave_resp.json()["detail"]
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 80
    assert len(client.get("/me/credit-logs", headers=p_headers).json()) == logs_before


def test_def10_leave_ongoing_activity_returns_409_without_penalty(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("def10_og_org")
    p_headers, p_user = register("def10_og_user")

    act = make_activity(org_headers, title="DEF-10 进行中活动", hours=2, duration_hours=2)
    assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
    logs_before = len(client.get("/me/credit-logs", headers=p_headers).json())

    # Advance clock by 3 hours -> started 1 hour ago, still ongoing.
    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=3))

    leave_resp = client.delete(f"/activities/{act['id']}/join", headers=p_headers)
    assert leave_resp.status_code == 409, leave_resp.text
    assert "已开始" in leave_resp.json()["detail"]
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 80
    assert len(client.get("/me/credit-logs", headers=p_headers).json()) == logs_before

    detail = client.get(f"/activities/{act['id']}", headers=org_headers).json()
    assert detail["status"] == "ongoing"
    assert detail["joined_count"] == 1
    assert [p["user_id"] for p in detail["participants"]] == [p_user["id"]]


def test_def10_leave_at_exact_start_time_boundary_returns_409(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("def10_eq_org")
    p_headers, _ = register("def10_eq_user")

    act = make_activity(org_headers, title="DEF-10 恰好开赛时刻", hours=2, duration_hours=2)
    assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201

    start_naive = services.ensure_aware_utc(
        services.datetime.fromisoformat(act["start_time"])
    ).replace(tzinfo=None)
    monkeypatch.setattr(services, "utcnow", lambda: start_naive)

    leave_resp = client.delete(f"/activities/{act['id']}/join", headers=p_headers)
    assert leave_resp.status_code == 409, leave_resp.text
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 80


def test_def10_legitimate_pre_start_cancellations_remain_unchanged(
    client, register, make_activity
):
    org_headers, _ = register("def10_ok_org")
    early_headers, _ = register("def10_ok_early")
    late_headers, _ = register("def10_ok_late")

    far_act = make_activity(org_headers, title="DEF-10 提前取消局", hours=24)
    soon_act = make_activity(org_headers, title="DEF-10 临期取消局", hours=0.5, duration_hours=1)

    early_join = client.post(f"/activities/{far_act['id']}/join", headers=early_headers)
    assert early_join.status_code == 201
    early_leave = client.delete(f"/activities/{far_act['id']}/join", headers=early_headers)
    assert early_leave.status_code == 200, early_leave.text
    assert early_leave.json()["is_late_cancel"] is False
    assert client.get("/me", headers=early_headers).json()["reliability_score"] == 80

    late_join = client.post(f"/activities/{soon_act['id']}/join", headers=late_headers)
    assert late_join.status_code == 201
    late_leave = client.delete(f"/activities/{soon_act['id']}/join", headers=late_headers)
    assert late_leave.status_code == 200, late_leave.text
    assert late_leave.json()["is_late_cancel"] is True
    assert client.get("/me", headers=late_headers).json()["reliability_score"] == 78
