"""Beta Sprint B8 regression tests for Issue #33 -- notification centre / reminders."""

from __future__ import annotations

from datetime import timedelta

import services


def test_issue33_empty_state_for_new_user(client, register):
    headers, _ = register("issue33_empty")
    resp = client.get("/reminders", headers=headers)
    assert resp.status_code == 200, resp.text
    assert resp.json() == []


def test_issue33_cancelled_registration_excluded_and_rejoin_restored(
    client, register, make_activity
):
    org_headers, _ = register("issue33_leave_org")
    joiner_headers, _ = register("issue33_leave_joiner")
    act = make_activity(org_headers, title="Issue33 取消报名提醒回归", hours=12)

    assert client.post(f"/activities/{act['id']}/join", headers=joiner_headers).status_code == 201
    initial = client.get("/reminders", headers=joiner_headers).json()
    assert [item["activity"]["id"] for item in initial] == [act["id"]]

    assert client.delete(f"/activities/{act['id']}/join", headers=joiner_headers).status_code == 200
    after_leave = client.get("/reminders", headers=joiner_headers).json()
    assert after_leave == []

    assert client.post(f"/activities/{act['id']}/join", headers=joiner_headers).status_code == 201
    after_rejoin = client.get("/reminders", headers=joiner_headers).json()
    assert [item["activity"]["id"] for item in after_rejoin] == [act["id"]]


def test_issue33_excludes_past_and_finished_and_orders_upcoming(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("issue33_ord_org")
    joiner_headers, joiner = register("issue33_ord_joiner")

    # 1. Activity starting in 2 hours (becomes past once clock advances by 3 hours)
    past_act = make_activity(org_headers, title="Issue33 已开始活动", hours=2)
    assert past_act["id"] > 0

    # 2. Future activity already closed via attendance (status=finished) -> must be excluded
    finished_act = make_activity(org_headers, title="Issue33 提前完赛活动", hours=12)
    assert (
        client.post(f"/activities/{finished_act['id']}/join", headers=joiner_headers).status_code
        == 201
    )
    att = client.post(
        f"/activities/{finished_act['id']}/attendance",
        headers=org_headers,
        json=[joiner["id"]],
    )
    assert att.status_code == 200, att.text

    # 3. Multiple upcoming active games (mixed organized & joined) -> sorted soonest first
    later_act = make_activity(org_headers, title="Issue33 较晚活动", hours=36)
    sooner_act = make_activity(joiner_headers, title="Issue33 较早活动", hours=8)
    join_sooner = client.post(f"/activities/{sooner_act['id']}/join", headers=org_headers)
    assert join_sooner.status_code == 201

    # Advance service clock by 3 hours so `past_act` is now in the past
    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=3))

    reminders = client.get("/reminders", headers=org_headers).json()
    titles = [item["activity"]["title"] for item in reminders]
    assert titles == ["Issue33 较早活动", "Issue33 较晚活动"]
    assert all(item["starts_in_minutes"] >= 0 for item in reminders)
    assert all(isinstance(item["message"], str) and item["message"] for item in reminders)

    joiner_reminders = client.get("/reminders", headers=joiner_headers).json()
    assert [item["activity"]["id"] for item in joiner_reminders] == [sooner_act["id"]]
    assert later_act["id"] not in [item["activity"]["id"] for item in joiner_reminders]
