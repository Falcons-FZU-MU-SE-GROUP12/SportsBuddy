"""Day 3 API fix regression tests for GET /activities?status=... refresh consistency.

Before the fix, `list_activities()` filtered on the persisted `Activity.status`
column in SQL before calling `refresh_activity_status()`. As a result, an
activity whose start/end time had elapsed could still leak into `?status=open`
(with a refreshed status of `finished`) while being missed by `?status=finished`
or `?status=ongoing`.
"""

from __future__ import annotations

from datetime import timedelta

import services


def test_day3_status_open_excludes_elapsed_activities_and_finished_includes_them(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("day3_sf_org")
    elapsed = make_activity(org_headers, title="Day3 已过结束时间活动", hours=1)
    upcoming = make_activity(org_headers, title="Day3 未来开放活动", hours=24)

    # Advance clock by 5 hours without opening detail first -> DB row is still `open`.
    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=5))

    open_resp = client.get("/activities", params={"status": "open"})
    assert open_resp.status_code == 200, open_resp.text
    open_items = open_resp.json()
    assert [it["id"] for it in open_items] == [upcoming["id"]]
    assert all(it["status"] == "open" for it in open_items)

    finished_resp = client.get("/activities", params={"status": "finished"})
    assert finished_resp.status_code == 200, finished_resp.text
    finished_items = finished_resp.json()
    assert [it["id"] for it in finished_items] == [elapsed["id"]]
    assert finished_items[0]["status"] == "finished"


def test_day3_status_ongoing_catches_newly_started_activity(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("day3_og_org")
    started = make_activity(org_headers, title="Day3 刚开场活动", hours=2)
    future = make_activity(org_headers, title="Day3 明晚活动", hours=26)

    # Advance clock by 3 hours -> `started` (starts at +2h, ends at +4h) is now ongoing.
    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=3))

    ongoing = client.get("/activities", params={"status": "ongoing"}).json()
    assert [it["id"] for it in ongoing] == [started["id"]]
    assert ongoing[0]["status"] == "ongoing"

    still_open = client.get("/activities", params={"status": "open"}).json()
    assert [it["id"] for it in still_open] == [future["id"]]


def test_day3_status_filter_pagination_counts_refreshed_rows_accurately(
    client, register, make_activity, monkeypatch
):
    org_headers, _ = register("day3_pg_org")
    make_activity(org_headers, title="Day3 过期局1", hours=1)
    make_activity(org_headers, title="Day3 过期局2", hours=1)
    open_a = make_activity(org_headers, title="Day3 有效局A", hours=12)
    open_b = make_activity(org_headers, title="Day3 有效局B", hours=18)

    real_utcnow = services.utcnow
    monkeypatch.setattr(services, "utcnow", lambda: real_utcnow() + timedelta(hours=5))

    page_0 = client.get(
        "/activities", params={"status": "open", "limit": 1, "offset": 0}
    ).json()
    page_1 = client.get(
        "/activities", params={"status": "open", "limit": 1, "offset": 1}
    ).json()
    assert [it["id"] for it in page_0] == [open_a["id"]]
    assert [it["id"] for it in page_1] == [open_b["id"]]
