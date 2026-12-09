"""Beta Sprint Day 2 tests for Issue #33 (B8) — Notification centre backend polish.

Covers optional `within_hours` / `limit` query filters, urgency tiers
(`imminent` / `today` / `upcoming`), `role` attribution (`organizer` vs
`participant`), checked-in retention, and consistency with `/me/stats`.
"""

from __future__ import annotations


def test_b8_reminders_within_hours_and_limit_filtering(client, register, make_activity):
    org_headers, _ = register("b8_win_org")
    usr_headers, _ = register("b8_win_usr")

    a2 = make_activity(org_headers, title="B8-2小时内活动", hours=1)
    a12 = make_activity(org_headers, title="B8-12小时后活动", hours=12)
    a72 = make_activity(org_headers, title="B8-72小时后活动", hours=72)
    for act in (a2, a12, a72):
        assert client.post(f"/activities/{act['id']}/join", headers=usr_headers).status_code == 201

    all_items = client.get("/reminders", headers=usr_headers).json()
    assert [it["activity"]["title"] for it in all_items] == [
        "B8-2小时内活动",
        "B8-12小时后活动",
        "B8-72小时后活动",
    ]

    within_24 = client.get(
        "/reminders", headers=usr_headers, params={"within_hours": 24}
    ).json()
    assert [it["activity"]["title"] for it in within_24] == [
        "B8-2小时内活动",
        "B8-12小时后活动",
    ]

    limited = client.get("/reminders", headers=usr_headers, params={"limit": 1}).json()
    assert [it["activity"]["title"] for it in limited] == ["B8-2小时内活动"]


def test_b8_reminders_invalid_query_params_return_422(client, register):
    headers, _ = register("b8_bad_params")
    too_small_h = client.get("/reminders", headers=headers, params={"within_hours": 0})
    too_large_h = client.get("/reminders", headers=headers, params={"within_hours": 999})
    assert too_small_h.status_code == 422
    assert too_large_h.status_code == 422
    assert client.get("/reminders", headers=headers, params={"limit": 0}).status_code == 422
    assert client.get("/reminders", headers=headers, params={"limit": 101}).status_code == 422


def test_b8_reminders_urgency_and_role_fields(client, register, make_activity):
    org_headers, _ = register("b8_role_org")
    peer_headers, _ = register("b8_role_peer")

    imminent_org = make_activity(org_headers, title="B8-临近发起局", hours=1)
    today_join = make_activity(peer_headers, title="B8-今日报名局", hours=10)
    later_org = make_activity(org_headers, title="B8-后天发起局", hours=48)
    assert (
        client.post(f"/activities/{today_join['id']}/join", headers=org_headers).status_code == 201
    )

    items = client.get("/reminders", headers=org_headers).json()
    by_id = {it["activity"]["id"]: it for it in items}

    assert by_id[imminent_org["id"]]["urgency"] == "imminent"
    assert by_id[imminent_org["id"]]["role"] == "organizer"

    assert by_id[today_join["id"]]["urgency"] == "today"
    assert by_id[today_join["id"]]["role"] == "participant"

    assert by_id[later_org["id"]]["urgency"] == "upcoming"
    assert by_id[later_org["id"]]["role"] == "organizer"


def test_b8_checked_in_upcoming_activity_remains_until_finished(client, register, make_activity):
    org_headers, _ = register("b8_ci_org")
    usr_headers, usr = register("b8_ci_usr")

    act = make_activity(org_headers, title="B8-提前签到活动", hours=6)
    assert client.post(f"/activities/{act['id']}/join", headers=usr_headers).status_code == 201
    detail = client.get(f"/activities/{act['id']}", headers=org_headers).json()
    ci = client.post(
        f"/activities/{act['id']}/checkin",
        headers=usr_headers,
        json={"code": detail["checkin_code"]},
    )
    assert ci.status_code == 200, ci.text

    # Before attendance closes the activity, it is still upcoming -> stays in reminders
    before = client.get("/reminders", headers=usr_headers).json()
    assert [it["activity"]["id"] for it in before] == [act["id"]]

    # Once attendance marks the activity finished, it disappears from reminders
    att = client.post(
        f"/activities/{act['id']}/attendance", headers=org_headers, json=[usr["id"]]
    )
    assert att.status_code == 200, att.text
    after = client.get("/reminders", headers=usr_headers).json()
    assert after == []


def test_b8_reminders_count_matches_me_stats(client, register, make_activity):
    org_headers, _ = register("b8_stat_org")
    usr_headers, _ = register("b8_stat_usr")

    a1 = make_activity(org_headers, title="B8-统计同步局1", hours=5)
    a2 = make_activity(org_headers, title="B8-统计同步局2", hours=20)
    assert client.post(f"/activities/{a1['id']}/join", headers=usr_headers).status_code == 201
    assert client.post(f"/activities/{a2['id']}/join", headers=usr_headers).status_code == 201

    reminders = client.get("/reminders", headers=usr_headers).json()
    stats = client.get("/me/stats", headers=usr_headers).json()
    assert len(reminders) == 2
    assert stats["upcoming_reminders_count"] == len(reminders)
