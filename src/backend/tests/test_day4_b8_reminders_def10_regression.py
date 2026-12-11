"""Day 4 B8 notification/reminder boundary regression tests (Issue #33 + DEF-10 #39).

Verifies that rejected leave_activity (409) calls on started/finished activities
never corrupt `/reminders` or `/me/stats`, confirms strict cross-user reminder
isolation, and validates early-leave/rejoin reminder restoration.
"""

from __future__ import annotations

from datetime import timedelta

import services


def test_day4_b8_failed_leave_on_started_or_finished_does_not_corrupt_reminders(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("day4_b8_def10_org")
    usr_headers, _ = register("day4_b8_def10_usr")

    soon_act = make_activity(org_headers, title="Day4 B8 已结束局", hours=1, duration_hours=2)
    future_act = make_activity(org_headers, title="Day4 B8 未来待开局", hours=30, duration_hours=2)
    assert client.post(f"/activities/{soon_act['id']}/join", headers=usr_headers).status_code == 201
    assert (
        client.post(f"/activities/{future_act['id']}/join", headers=usr_headers).status_code == 201
    )

    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=5))

    # Attempting to cancel the finished activity must return 409 and leave reminders accurate.
    leave_resp = client.delete(f"/activities/{soon_act['id']}/join", headers=usr_headers)
    assert leave_resp.status_code == 409, leave_resp.text

    rems = client.get("/reminders", headers=usr_headers).json()
    assert [it["activity"]["id"] for it in rems] == [future_act["id"]]
    assert rems[0]["role"] == "participant"
    assert rems[0]["urgency"] == "upcoming"
    stats = client.get("/me/stats", headers=usr_headers).json()
    assert stats["upcoming_reminders_count"] == 1


def test_day4_b8_reminders_are_strictly_isolated_across_users(client, register, make_activity):
    alice_headers, _ = register("day4_b8_iso_alice")
    bob_headers, _ = register("day4_b8_iso_bob")
    carol_headers, _ = register("day4_b8_iso_carol")

    alice_act = make_activity(alice_headers, title="Day4 B8 Alice 局", hours=6)
    bob_act = make_activity(bob_headers, title="Day4 B8 Bob 局", hours=10)
    alice_join = client.post(f"/activities/{bob_act['id']}/join", headers=alice_headers)
    assert alice_join.status_code == 201

    alice_rems = client.get("/reminders", headers=alice_headers).json()
    assert [(it["activity"]["id"], it["role"]) for it in alice_rems] == [
        (alice_act["id"], "organizer"),
        (bob_act["id"], "participant"),
    ]

    bob_rems = client.get("/reminders", headers=bob_headers).json()
    assert [(it["activity"]["id"], it["role"]) for it in bob_rems] == [
        (bob_act["id"], "organizer"),
    ]

    carol_rems = client.get("/reminders", headers=carol_headers).json()
    assert carol_rems == []
    assert client.get("/me/stats", headers=carol_headers).json()["upcoming_reminders_count"] == 0


def test_day4_b8_early_leave_and_rejoin_keeps_reminders_and_stats_in_sync(
    client, register, make_activity
):
    org_headers, _ = register("day4_b8_sync_org")
    usr_headers, _ = register("day4_b8_sync_usr")

    act = make_activity(org_headers, title="Day4 B8 取消重报同步局", hours=8)
    assert client.post(f"/activities/{act['id']}/join", headers=usr_headers).status_code == 201
    assert client.get("/me/stats", headers=usr_headers).json()["upcoming_reminders_count"] == 1

    left = client.delete(f"/activities/{act['id']}/join", headers=usr_headers)
    assert left.status_code == 200
    assert client.get("/reminders", headers=usr_headers).json() == []
    assert client.get("/me/stats", headers=usr_headers).json()["upcoming_reminders_count"] == 0

    rejoin = client.post(f"/activities/{act['id']}/join", headers=usr_headers)
    assert rejoin.status_code == 201
    rems = client.get("/reminders", headers=usr_headers).json()
    assert len(rems) == 1
    assert rems[0]["activity"]["id"] == act["id"]
    assert rems[0]["role"] == "participant"
    assert rems[0]["urgency"] == "today"
    assert client.get("/me/stats", headers=usr_headers).json()["upcoming_reminders_count"] == 1
