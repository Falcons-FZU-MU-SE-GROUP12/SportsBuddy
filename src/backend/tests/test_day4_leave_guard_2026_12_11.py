"""Day 4 regression tests for DEF-10 (#39): leave guard on started/finished activities.

Reported behaviour before the fix: a ``finished`` activity still rendered (and
accepted) "取消报名", silently cancelling the registration and deducting 2
credit points, with the copy "距开始不足 2 小时" even though the activity had
already ended.

This file pins the backend half of the fix:
- finished -> 409, credit unchanged
- ongoing  -> 409
- upcoming -> still cancellable (control), proves the guard is not over-broad
"""

from __future__ import annotations

from datetime import timedelta

import services


def _join(client, activity_id: int, headers: dict) -> None:
    resp = client.post(f"/activities/{activity_id}/join", headers=headers)
    assert resp.status_code == 201, resp.text


def test_day4_finished_activity_rejects_leave_and_keeps_credit(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("d4_fin_org")
    joiner_headers, _ = register("d4_fin_joiner")
    activity = make_activity(org_headers, title="Day4 已结束局", hours=1, capacity=4)
    _join(client, activity["id"], joiner_headers)

    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=5))

    before = client.get("/me", headers=joiner_headers).json()["reliability_score"]
    resp = client.delete(f"/activities/{activity['id']}/join", headers=joiner_headers)
    assert resp.status_code == 409, resp.text

    after = client.get("/me", headers=joiner_headers).json()["reliability_score"]
    assert after == before, (before, after)


def test_day4_ongoing_activity_rejects_leave(client, register, make_activity, monkeypatch):
    org_headers, _ = register("d4_ong_org")
    joiner_headers, _ = register("d4_ong_joiner")
    activity = make_activity(org_headers, title="Day4 进行中局", hours=2, capacity=4)
    _join(client, activity["id"], joiner_headers)

    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=3))

    resp = client.delete(f"/activities/{activity['id']}/join", headers=joiner_headers)
    assert resp.status_code == 409, resp.text


def test_day4_upcoming_activity_still_allows_leave(client, register, make_activity):
    org_headers, _ = register("d4_open_org")
    joiner_headers, _ = register("d4_open_joiner")
    activity = make_activity(org_headers, title="Day4 未开始局", hours=24, capacity=4)
    _join(client, activity["id"], joiner_headers)

    resp = client.delete(f"/activities/{activity['id']}/join", headers=joiner_headers)
    assert resp.status_code == 200, resp.text
    assert resp.json()["status"] == "cancelled"
