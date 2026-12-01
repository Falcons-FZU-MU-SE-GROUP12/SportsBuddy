"""Beta Sprint tests for keyword search, only_available pagination, NL parsing & matching."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from conftest import future_iso

import services
from models import SkillLevel


def test_activity_keyword_search_matches_title_location_description_and_sport(
    client, register
):
    headers, _ = register("beta_search_org")
    payloads = [
        {
            "title": "Alpha 3V3 半场对抗",
            "sport": "篮球",
            "campus": "旗山校区",
            "location": "风雨操场",
            "description": "欢迎各路朋友",
            "start_time": future_iso(10),
            "end_time": future_iso(12),
            "capacity": 6,
        },
        {
            "title": "周六娱乐局",
            "sport": "羽毛球",
            "campus": "铜盘校区",
            "location": "北区综合馆 B2",
            "description": "自带球拍，轻松出汗",
            "start_time": future_iso(14),
            "end_time": future_iso(16),
            "capacity": 4,
        },
        {
            "title": "操场打卡",
            "sport": "跑步",
            "campus": "旗山校区",
            "location": "一区田径场",
            "description": "配速 530 夜跑拉练",
            "start_time": future_iso(18),
            "end_time": future_iso(20),
            "capacity": 8,
        },
    ]
    for payload in payloads:
        assert client.post("/activities", headers=headers, json=payload).status_code == 201

    # Case-insensitive title match
    by_title = client.get("/activities", params={"q": "alpha 3v3"}).json()
    assert [a["title"] for a in by_title] == ["Alpha 3V3 半场对抗"]

    # Location match
    by_location = client.get("/activities", params={"q": "综合馆 b2"}).json()
    assert [a["title"] for a in by_location] == ["周六娱乐局"]

    # Description match
    by_desc = client.get("/activities", params={"q": "配速 530"}).json()
    assert [a["title"] for a in by_desc] == ["操场打卡"]

    # Sport match
    by_sport = client.get("/activities", params={"q": "羽毛球"}).json()
    assert [a["title"] for a in by_sport] == ["周六娱乐局"]

    # Blank q returns all
    blank = client.get("/activities", params={"q": "   "}).json()
    assert len(blank) == 3


def test_only_available_filters_before_pagination(client, register, make_activity):
    org_headers, _ = register("beta_pg_org")
    p1_headers, _ = register("beta_pg_p1")
    p2_headers, _ = register("beta_pg_p2")

    # First two activities fill up completely (capacity=2).
    full_1 = make_activity(org_headers, title="满员局 1", hours=4, capacity=2)
    full_2 = make_activity(org_headers, title="满员局 2", hours=6, capacity=2)
    open_1 = make_activity(org_headers, title="可报局 1", hours=8, capacity=4)
    open_2 = make_activity(org_headers, title="可报局 2", hours=10, capacity=4)

    for act in (full_1, full_2):
        assert client.post(f"/activities/{act['id']}/join", headers=p1_headers).status_code == 201
        assert client.post(f"/activities/{act['id']}/join", headers=p2_headers).status_code == 201

    page_0 = client.get(
        "/activities", params={"only_available": "true", "limit": 1, "offset": 0}
    ).json()
    page_1 = client.get(
        "/activities", params={"only_available": "true", "limit": 1, "offset": 1}
    ).json()

    assert [a["id"] for a in page_0] == [open_1["id"]]
    assert [a["id"] for a in page_1] == [open_2["id"]]


def test_only_available_excludes_cancelled_before_pagination(client, register, make_activity):
    org_headers, _ = register("beta_pg_corg")
    cancelled = make_activity(org_headers, title="已取消局", hours=4, capacity=4)
    open_act = make_activity(org_headers, title="开放局", hours=8, capacity=4)
    client.post(f"/activities/{cancelled['id']}/cancel", headers=org_headers)

    page = client.get(
        "/activities", params={"only_available": "true", "limit": 1, "offset": 0}
    ).json()
    assert [a["id"] for a in page] == [open_act["id"]]


def test_parse_nl_synonyms_for_sports_campuses_and_skills():
    r1 = services.parse_natural_language("想在旗山打羽球，小白求带")
    assert r1["sport"] == "羽毛球"
    assert r1["campus"] == "旗山校区"
    assert r1["skill_level"] is SkillLevel.beginner

    r2 = services.parse_natural_language("铜盘有没有打乒球的萌新")
    assert r2["sport"] == "乒乓球"
    assert r2["campus"] == "铜盘校区"
    assert r2["skill_level"] is SkillLevel.beginner

    r3 = services.parse_natural_language("怡山去健身房找大神一起练")
    assert r3["sport"] == "健身"
    assert r3["campus"] == "怡山校区"
    assert r3["skill_level"] is SkillLevel.advanced

    r4 = services.parse_natural_language("泉港打篮球")
    assert r4["sport"] == "篮球"
    assert r4["campus"] == "泉港校区"


def test_parse_nl_without_time_words_omits_time_fields():
    parsed = services.parse_natural_language("旗山打羽球，小白")
    assert "available_from" not in parsed
    assert "available_to" not in parsed
    assert "time_hint" not in parsed


def test_parse_nl_time_expressions_produce_utc_windows():
    # Fixed reference: Wednesday 2026-06-10 10:00 CST (02:00 UTC)
    ref_utc = datetime(2026, 6, 10, 2, 0, tzinfo=UTC)

    tonight = services.parse_natural_language("今晚想打篮球", now=ref_utc)
    assert tonight["time_hint"] == "今晚"
    assert tonight["available_from"] == datetime(2026, 6, 10, 10, 0, tzinfo=UTC)  # 18:00 CST
    assert tonight["available_to"] == datetime(2026, 6, 10, 16, 0, tzinfo=UTC)  # 24:00 CST

    tomorrow_night = services.parse_natural_language("明晚打羽球", now=ref_utc)
    assert tomorrow_night["time_hint"] == "明晚"
    assert tomorrow_night["available_from"] == datetime(2026, 6, 11, 10, 0, tzinfo=UTC)
    assert tomorrow_night["available_to"] == datetime(2026, 6, 11, 16, 0, tzinfo=UTC)

    day_after = services.parse_natural_language("后天下午打网球", now=ref_utc)
    assert day_after["time_hint"] == "后天下午"
    assert day_after["available_from"] == datetime(2026, 6, 12, 4, 0, tzinfo=UTC)  # 12:00 CST
    assert day_after["available_to"] == datetime(2026, 6, 12, 10, 0, tzinfo=UTC)  # 18:00 CST

    today = services.parse_natural_language("今天打篮球", now=ref_utc)
    assert today["time_hint"] == "今天"
    assert today["available_from"] < today["available_to"]

    tomorrow_morning = services.parse_natural_language("明天上午跑步", now=ref_utc)
    assert tomorrow_morning["time_hint"] == "明天上午"
    assert tomorrow_morning["available_from"] == datetime(2026, 6, 10, 22, 0, tzinfo=UTC)
    assert tomorrow_morning["available_to"] == datetime(2026, 6, 11, 4, 0, tzinfo=UTC)


def test_parse_nl_weekend_and_bare_period_rollover():
    # Fixed reference: Wednesday 2026-06-10 15:00 CST (07:00 UTC)
    ref_utc = datetime(2026, 6, 10, 7, 0, tzinfo=UTC)

    weekend = services.parse_natural_language("周末打羽毛球", now=ref_utc)
    assert weekend["time_hint"] == "周末"
    # Saturday 2026-06-13 00:00 CST = 2026-06-12 16:00 UTC
    assert weekend["available_from"] == datetime(2026, 6, 12, 16, 0, tzinfo=UTC)
    # Monday 2026-06-15 00:00 CST = 2026-06-14 16:00 UTC
    assert weekend["available_to"] == datetime(2026, 6, 14, 16, 0, tzinfo=UTC)

    # Morning (06:00-12:00 CST) already passed at 15:00 CST -> rolls over to tomorrow morning.
    morning = services.parse_natural_language("上午跑步", now=ref_utc)
    assert morning["time_hint"] == "上午"
    assert morning["available_from"] == datetime(2026, 6, 10, 22, 0, tzinfo=UTC)
    assert morning["available_to"] == datetime(2026, 6, 11, 4, 0, tzinfo=UTC)

    # Evening (18:00-24:00 CST) has not passed yet at 15:00 CST -> stays today.
    evening = services.parse_natural_language("晚上打球", now=ref_utc)
    assert evening["time_hint"] == "晚上"
    assert evening["available_from"] == datetime(2026, 6, 10, 10, 0, tzinfo=UTC)


def test_match_prefers_reliable_organizer_and_populates_explanation(
    client, register, make_activity
):
    high_org_headers, _ = register("beta_m_high")
    low_org_headers, _low_org = register("beta_m_low")
    helper_headers, _ = register("beta_m_helper")
    seeker_headers, _ = register("beta_m_seeker")

    # Drop low_org below 80 by recording a no-show on a helper's activity.
    penalty_act = make_activity(helper_headers, title="扣分局", hours=48)
    client.post(f"/activities/{penalty_act['id']}/join", headers=low_org_headers)
    client.post(f"/activities/{penalty_act['id']}/attendance", headers=helper_headers, json=[])
    assert client.get("/me", headers=low_org_headers).json()["reliability_score"] == 70

    # Boost high_org to 82 via a check-in on a separate sport so it does not
    # appear in the basketball match query below.
    boost_act = make_activity(helper_headers, sport="羽毛球", title="加分局", hours=48)
    client.post(f"/activities/{boost_act['id']}/join", headers=high_org_headers)
    code = client.get(f"/activities/{boost_act['id']}", headers=helper_headers).json()[
        "checkin_code"
    ]
    client.post(
        f"/activities/{boost_act['id']}/checkin", headers=high_org_headers, json={"code": code}
    )

    make_activity(low_org_headers, sport="篮球", title="低信用发起局", hours=24)
    make_activity(high_org_headers, sport="篮球", title="高信用发起局", hours=24)

    resp = client.get(
        "/match", headers=seeker_headers, params={"sport": "篮球", "campus": "旗山校区"}
    )
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert [i["activity"]["title"] for i in items[:2]] == ["高信用发起局", "低信用发起局"]
    assert items[0]["reason"]["organizer_reliable"] is True
    assert items[1]["reason"]["organizer_reliable"] is False
    assert " · " in items[0]["reason"]["explanation"]
    assert "高信用发起人" in items[0]["reason"]["explanation"]


def test_match_favorite_sport_bonus_applies_only_when_sport_filter_is_absent(
    client, register, make_activity
):
    org_headers, _ = register("beta_fav_org")
    seeker_headers, _ = register("beta_fav_seeker", favorite_sports=["羽毛球"])

    make_activity(org_headers, sport="篮球", title="普通篮球局", hours=24)
    make_activity(org_headers, sport="羽毛球", title="偏好羽毛球局", hours=24)

    # No sport filter -> favorite sport gets +8 bonus and favorite_match=True.
    broad = client.get("/match", headers=seeker_headers).json()
    assert broad["items"][0]["activity"]["title"] == "偏好羽毛球局"
    assert broad["items"][0]["reason"]["favorite_match"] is True
    assert "常玩项目(羽毛球)" in broad["items"][0]["reason"]["explanation"]
    assert broad["items"][1]["reason"]["favorite_match"] is False
    assert broad["items"][0]["score"] > broad["items"][1]["score"]

    # Explicit sport filter -> sport=True, favorite_match=False.
    strict = client.get("/match", headers=seeker_headers, params={"sport": "羽毛球"}).json()
    assert strict["count"] == 1
    assert strict["items"][0]["reason"]["sport"] is True
    assert strict["items"][0]["reason"]["favorite_match"] is False


def test_match_parse_uses_strict_time_window_when_matching_activity_exists(
    client, register
):
    org_headers, _ = register("beta_tp_org")
    seeker_headers, _ = register("beta_tp_seeker")

    # Compute tomorrow afternoon in China time (UTC+8) so the strict window is guaranteed future.
    now_cn = datetime.now(services.CHINA_TZ)
    tomorrow_base = now_cn.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    tmr_start = (tomorrow_base + timedelta(hours=14)).astimezone(UTC)
    tmr_end = tmr_start + timedelta(hours=2)

    far_start = tmr_start + timedelta(days=3)
    far_end = far_start + timedelta(hours=2)

    for title, start, end in (
        ("明天下午羽毛球", tmr_start, tmr_end),
        ("大后天羽毛球", far_start, far_end),
    ):
        resp = client.post(
            "/activities",
            headers=org_headers,
            json={
                "title": title,
                "sport": "羽毛球",
                "campus": "旗山校区",
                "location": "羽毛球馆",
                "start_time": start.isoformat(),
                "end_time": end.isoformat(),
                "capacity": 4,
            },
        )
        assert resp.status_code == 201, resp.text

    parsed = client.get(
        "/match/parse", headers=seeker_headers, params={"q": "明天下午想在旗山打羽球"}
    )
    assert parsed.status_code == 200
    body = parsed.json()
    assert body["query"]["sport"] == "羽毛球"
    assert body["query"]["campus"] == "旗山校区"
    assert body["query"]["time_hint"] == "明天下午"
    assert [item["activity"]["title"] for item in body["items"]] == ["明天下午羽毛球"]
    assert body["items"][0]["reason"]["time"] is True


def test_match_parse_relaxes_time_window_when_strict_window_has_no_matches(
    client, register, make_activity
):
    org_headers, _ = register("beta_relax_org")
    seeker_headers, _ = register("beta_relax_seeker")
    # Activity is 72h in the future -> outside "今晚".
    make_activity(org_headers, sport="篮球", title="三天后篮球局", campus="旗山校区", hours=72)

    resp = client.get(
        "/match/parse", headers=seeker_headers, params={"q": "今晚想在旗山打篮球"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["query"]["sport"] == "篮球"
    assert body["query"]["campus"] == "旗山校区"
    assert body["query"]["time_hint"] == "今晚"
    assert [item["activity"]["title"] for item in body["items"]] == ["三天后篮球局"]
