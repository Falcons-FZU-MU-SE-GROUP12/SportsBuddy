"""Day 3 final boundary regression tests for Issue #33 (B8) Notification Centre.

Covers sub-minute lead time copy, exact urgency tier thresholds (120m / 1440m),
full-capacity upcoming retention for both roles, instant clearing on activity
cancellation (synced with `/me/stats`), and extreme valid query bounds.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta


def _create_with_offset(
    client,
    headers: dict[str, str],
    *,
    title: str,
    delta: timedelta,
    capacity: int = 4,
) -> dict:
    start = datetime.now(UTC) + delta
    end = start + timedelta(hours=2)
    resp = client.post(
        "/activities",
        headers=headers,
        json={
            "title": title,
            "sport": "篮球",
            "campus": "旗山校区",
            "location": "风雨操场",
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "capacity": capacity,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_b8_imminent_under_one_minute_uses_starting_soon_copy(client, register):
    org_headers, _ = register("day3_b8_soon_org")
    act = _create_with_offset(
        client, org_headers, title="Day3 一分钟内开赛", delta=timedelta(seconds=45)
    )

    items = client.get("/reminders", headers=org_headers).json()
    assert len(items) == 1
    assert items[0]["activity"]["id"] == act["id"]
    assert items[0]["starts_in_minutes"] == 0
    assert items[0]["urgency"] == "imminent"
    assert items[0]["role"] == "organizer"
    assert "即将开始" in items[0]["message"]


def test_b8_urgency_tier_exact_thresholds(client, register):
    org_headers, _ = register("day3_b8_tier_org")

    a_imm = _create_with_offset(
        client, org_headers, title="Day3 118分钟-imminent", delta=timedelta(minutes=118)
    )
    a_today_low = _create_with_offset(
        client, org_headers, title="Day3 125分钟-today", delta=timedelta(minutes=125)
    )
    a_today_high = _create_with_offset(
        client, org_headers, title="Day3 23h50m-today", delta=timedelta(hours=23, minutes=50)
    )
    a_upcoming = _create_with_offset(
        client, org_headers, title="Day3 25小时-upcoming", delta=timedelta(hours=25)
    )

    items = client.get("/reminders", headers=org_headers).json()
    assert [it["activity"]["id"] for it in items] == [
        a_imm["id"],
        a_today_low["id"],
        a_today_high["id"],
        a_upcoming["id"],
    ]
    assert [it["urgency"] for it in items] == ["imminent", "today", "today", "upcoming"]


def test_b8_full_upcoming_activity_stays_in_reminders_for_both_roles(
    client, register, make_activity
):
    org_headers, _ = register("day3_b8_full_org")
    p1_headers, _ = register("day3_b8_full_p1")
    p2_headers, _ = register("day3_b8_full_p2")

    act = make_activity(org_headers, title="Day3 满员仍提醒局", capacity=2, hours=5)
    assert client.post(f"/activities/{act['id']}/join", headers=p1_headers).status_code == 201
    assert client.post(f"/activities/{act['id']}/join", headers=p2_headers).status_code == 201

    detail = client.get(f"/activities/{act['id']}", headers=org_headers).json()
    assert detail["status"] == "full"

    org_rems = client.get("/reminders", headers=org_headers).json()
    p1_rems = client.get("/reminders", headers=p1_headers).json()
    assert len(org_rems) == 1 and org_rems[0]["role"] == "organizer"
    assert len(p1_rems) == 1 and p1_rems[0]["role"] == "participant"
    assert p1_rems[0]["activity"]["status"] == "full"


def test_b8_cancelled_activity_immediately_clears_reminders_and_stats(
    client, register, make_activity
):
    org_headers, _ = register("day3_b8_can_org")
    usr_headers, _ = register("day3_b8_can_usr")

    act = make_activity(org_headers, title="Day3 取消同步清空局", hours=8)
    assert client.post(f"/activities/{act['id']}/join", headers=usr_headers).status_code == 201
    assert client.get("/me/stats", headers=usr_headers).json()["upcoming_reminders_count"] == 1

    cancel = client.post(f"/activities/{act['id']}/cancel", headers=org_headers)
    assert cancel.status_code == 200, cancel.text

    assert client.get("/reminders", headers=org_headers).json() == []
    assert client.get("/reminders", headers=usr_headers).json() == []
    assert client.get("/me/stats", headers=org_headers).json()["upcoming_reminders_count"] == 0
    assert client.get("/me/stats", headers=usr_headers).json()["upcoming_reminders_count"] == 0


def test_b8_within_hours_and_limit_exact_extremes_and_multi_role_ordering(client, register):
    org_headers, _ = register("day3_b8_ext_org")
    peer_headers, _ = register("day3_b8_ext_peer")

    a_30m = _create_with_offset(
        client, org_headers, title="Day3 30分钟发起局", delta=timedelta(minutes=30)
    )
    a_500h = _create_with_offset(
        client, peer_headers, title="Day3 500小时报名局", delta=timedelta(hours=500)
    )
    a_800h = _create_with_offset(
        client, org_headers, title="Day3 800小时超窗局", delta=timedelta(hours=800)
    )
    assert client.post(f"/activities/{a_500h['id']}/join", headers=org_headers).status_code == 201

    h1 = client.get("/reminders", headers=org_headers, params={"within_hours": 1, "limit": 1})
    assert h1.status_code == 200
    assert [it["activity"]["id"] for it in h1.json()] == [a_30m["id"]]

    h720 = client.get(
        "/reminders", headers=org_headers, params={"within_hours": 720, "limit": 100}
    )
    assert h720.status_code == 200
    items_720 = h720.json()
    assert [it["activity"]["id"] for it in items_720] == [a_30m["id"], a_500h["id"]]
    assert [it["role"] for it in items_720] == ["organizer", "participant"]

    unbounded = client.get("/reminders", headers=org_headers, params={"limit": 100}).json()
    assert [it["activity"]["id"] for it in unbounded] == [a_30m["id"], a_500h["id"], a_800h["id"]]
