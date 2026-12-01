"""Beta Sprint boundary, resilience, seed idempotency, and concurrency tests."""

from __future__ import annotations

import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from conftest import future_iso
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

import db as db_module
import services
from models import Activity, CreditLog, Registration, User
from schemas import ActivityCreate, UserRegister

BACKEND_ROOT = Path(__file__).resolve().parents[1]


def _file_session_factory(db_path: Path):
    url = f"sqlite:///{db_path.as_posix()}"
    engine = create_engine(url, connect_args={"check_same_thread": False, "timeout": 30})

    @event.listens_for(engine, "connect")
    def _on_connect(dbapi_connection, _connection_record) -> None:
        dbapi_connection.isolation_level = None

    @event.listens_for(engine, "begin")
    def _on_begin(conn) -> None:
        conn.exec_driver_sql("BEGIN IMMEDIATE")

    db_module.Base.metadata.create_all(bind=engine)
    return engine, sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def test_checkin_at_score_cap_100_records_zero_delta_log(client, register, make_activity):
    org_headers, _ = register("beta_cap_org")
    p_headers, _ = register("beta_cap_p")

    for i in range(11):
        act = make_activity(org_headers, title=f"封顶签到 {i}")
        assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
        code = client.get(f"/activities/{act['id']}", headers=org_headers).json()["checkin_code"]
        assert (
            client.post(
                f"/activities/{act['id']}/checkin", headers=p_headers, json={"code": code}
            ).status_code
            == 200
        )

    logs = client.get("/me/credit-logs", headers=p_headers).json()
    assert logs[0]["event_type"] == "checkin"
    assert logs[0]["delta"] == 0
    assert logs[0]["score_after"] == 100
    assert logs[1]["delta"] == 2
    assert logs[1]["score_after"] == 100


def test_no_show_floor_at_zero_clamps_and_logs_without_negative_score(
    client, register, make_activity
):
    org_headers, _ = register("beta_fl_org")
    p_headers, _ = register("beta_fl_p")

    activities = [make_activity(org_headers, title=f"爽约触底 {i}") for i in range(9)]
    for act in activities:
        assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
    for act in activities:
        assert (
            client.post(
                f"/activities/{act['id']}/attendance", headers=org_headers, json=[]
            ).status_code
            == 200
        )

    me = client.get("/me", headers=p_headers).json()
    assert me["reliability_score"] == 0

    logs = client.get("/me/credit-logs", headers=p_headers).json()
    no_show_logs = [log for log in logs if log["event_type"] == "no_show"]
    # 80 -> 70 -> ... -> 0 (8 score-changing no-shows; 9th stays at 0 without negative score).
    assert len(no_show_logs) == 8
    assert no_show_logs[0]["score_after"] == 0
    assert all(log["score_after"] >= 0 for log in logs)


def test_activity_update_boundaries_and_duplicate_cancel(client, register, make_activity):
    org_headers, _ = register("beta_upd_org")
    p1_headers, _ = register("beta_upd_p1")
    p2_headers, _ = register("beta_upd_p2")
    p3_headers, _ = register("beta_upd_p3")

    act = make_activity(org_headers, title="边界测试局", capacity=4)
    for headers in (p1_headers, p2_headers, p3_headers):
        assert client.post(f"/activities/{act['id']}/join", headers=headers).status_code == 201

    # Shrinking capacity below joined_count (3) must fail with 400.
    shrink = client.patch(
        f"/activities/{act['id']}", headers=org_headers, json={"capacity": 2}
    )
    assert shrink.status_code == 400
    assert "容量" in shrink.json()["detail"]

    # Inverted time window must fail with 400.
    inverted = client.patch(
        f"/activities/{act['id']}",
        headers=org_headers,
        json={"start_time": future_iso(30), "end_time": future_iso(28)},
    )
    assert inverted.status_code == 400

    # Cancelling twice fails cleanly with 400.
    assert client.post(f"/activities/{act['id']}/cancel", headers=org_headers).status_code == 200
    again = client.post(f"/activities/{act['id']}/cancel", headers=org_headers)
    assert again.status_code == 400


def test_rejoin_after_early_cancel_toggles_full_and_open_status(client, register, make_activity):
    org_headers, _ = register("beta_rj_org")
    p1_headers, _ = register("beta_rj_p1")
    p2_headers, _ = register("beta_rj_p2")

    act = make_activity(org_headers, title="重报切换局", capacity=2, hours=48)
    assert client.post(f"/activities/{act['id']}/join", headers=p1_headers).status_code == 201
    assert client.post(f"/activities/{act['id']}/join", headers=p2_headers).status_code == 201
    assert client.get(f"/activities/{act['id']}").json()["status"] == "full"

    assert client.delete(f"/activities/{act['id']}/join", headers=p2_headers).status_code == 200
    assert client.get(f"/activities/{act['id']}").json()["status"] == "open"

    rejoined = client.post(
        f"/activities/{act['id']}/join", headers=p2_headers, json={"note": "又空出时间了"}
    )
    assert rejoined.status_code == 201
    assert rejoined.json()["status"] == "registered"
    assert client.get(f"/activities/{act['id']}").json()["status"] == "full"


def test_geo_checkin_300m_fence_boundary(client, register, make_activity):
    org_headers, _ = register("beta_geo_org")
    p_headers, _ = register("beta_geo_p")
    act = make_activity(org_headers, latitude=26.0565, longitude=119.1966)
    client.post(f"/activities/{act['id']}/join", headers=p_headers)

    # ~400m north (~0.0036 deg latitude) -> rejected.
    outside = client.post(
        f"/activities/{act['id']}/checkin",
        headers=p_headers,
        json={"latitude": 26.0601, "longitude": 119.1966},
    )
    assert outside.status_code == 403

    # ~100m north (~0.0009 deg latitude) -> accepted.
    inside = client.post(
        f"/activities/{act['id']}/checkin",
        headers=p_headers,
        json={"latitude": 26.0574, "longitude": 119.1966},
    )
    assert inside.status_code == 200
    assert inside.json()["method"] == "geo"
    assert inside.json()["distance_m"] <= 300


def test_concurrent_join_capacity_holds_under_file_sqlite(tmp_path):
    engine, session_factory = _file_session_factory(tmp_path / "conc_cap.db")
    try:
        with session_factory() as db:
            org = services.register_user(
                db,
                UserRegister(username="cc_org", password="secret123", nickname="发起人"),
            )
            activity = services.create_activity(
                db,
                org,
                ActivityCreate(
                    title="并发抢位局",
                    sport="篮球",
                    campus="旗山校区",
                    start_time=future_iso(24),
                    end_time=future_iso(26),
                    capacity=2,
                ),
            )
            activity_id = activity.id
            user_ids = [
                services.register_user(
                    db,
                    UserRegister(
                        username=f"cc_u{i}", password="secret123", nickname=f"选手{i}"
                    ),
                ).id
                for i in range(8)
            ]

        barrier = threading.Barrier(len(user_ids))

        def _worker(uid: int) -> int:
            barrier.wait()
            with session_factory() as db:
                act = db.get(Activity, activity_id)
                usr = db.get(User, uid)
                assert act is not None and usr is not None
                try:
                    services.join_activity(db, act, usr)
                    return 201
                except services.ServiceError as exc:
                    return exc.status_code

        with ThreadPoolExecutor(max_workers=len(user_ids)) as pool:
            statuses = list(pool.map(_worker, user_ids))

        assert statuses.count(201) == 2
        assert statuses.count(409) == 6

        with session_factory() as db:
            active_regs = db.scalars(
                select(Registration).where(Registration.activity_id == activity_id)
            ).all()
            assert len(active_regs) == 2
    finally:
        engine.dispose()


def test_concurrent_same_user_double_join_serialized(tmp_path):
    engine, session_factory = _file_session_factory(tmp_path / "conc_dup.db")
    try:
        with session_factory() as db:
            org = services.register_user(
                db,
                UserRegister(username="cd_org", password="secret123", nickname="发起人"),
            )
            user = services.register_user(
                db,
                UserRegister(username="cd_u1", password="secret123", nickname="重复点击者"),
            )
            activity = services.create_activity(
                db,
                org,
                ActivityCreate(
                    title="并发防重局",
                    sport="羽毛球",
                    campus="旗山校区",
                    start_time=future_iso(24),
                    end_time=future_iso(26),
                    capacity=6,
                ),
            )
            activity_id, user_id = activity.id, user.id

        threads = 4
        barrier = threading.Barrier(threads)

        def _worker(_index: int) -> int:
            barrier.wait()
            with session_factory() as db:
                act = db.get(Activity, activity_id)
                usr = db.get(User, user_id)
                assert act is not None and usr is not None
                try:
                    services.join_activity(db, act, usr)
                    return 201
                except services.ServiceError as exc:
                    return exc.status_code

        with ThreadPoolExecutor(max_workers=threads) as pool:
            statuses = list(pool.map(_worker, range(threads)))

        assert statuses.count(201) == 1
        assert statuses.count(409) == threads - 1
    finally:
        engine.dispose()


def test_seed_demo_is_idempotent_and_populates_beta_data(tmp_path):
    db_path = tmp_path / "seed_test.db"
    env = dict(os.environ)
    env["SPORTMATE_DATABASE_URL"] = f"sqlite:///{db_path.as_posix()}"

    for _ in range(2):
        run = subprocess.run(
            [sys.executable, "seed_demo.py"],
            cwd=BACKEND_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert run.returncode == 0, run.stderr or run.stdout

    engine = create_engine(f"sqlite:///{db_path.as_posix()}")
    try:
        session_cls = sessionmaker(bind=engine)
        with session_cls() as db:
            users = {u.username: u for u in db.scalars(select(User)).all()}
            assert set(users) == {"demo_org", "demo_lisi", "demo_wangwu"}
            assert users["demo_lisi"].favorite_sports != ""
            assert users["demo_lisi"].reliability_score == 82
            assert users["demo_lisi"].completed_count == 1

            activities = db.scalars(select(Activity)).all()
            assert len(activities) == 4  # 3 upcoming + 1 historical finished

            lisi_logs = db.scalars(
                select(CreditLog).where(CreditLog.user_id == users["demo_lisi"].id)
            ).all()
            assert len(lisi_logs) == 2  # initial + checkin (not duplicated on 2nd run)
    finally:
        engine.dispose()


def test_late_cancel_after_checkin_logs_combined_delta(client, register, make_activity):
    org_headers, _ = register("beta_lcck_org")
    p_headers, _ = register("beta_lcck_p")

    act = make_activity(org_headers, title="签到后临近取消局", hours=0.5, duration_hours=1)
    assert client.post(f"/activities/{act['id']}/join", headers=p_headers).status_code == 201
    code = client.get(f"/activities/{act['id']}", headers=org_headers).json()["checkin_code"]
    assert (
        client.post(
            f"/activities/{act['id']}/checkin", headers=p_headers, json={"code": code}
        ).status_code
        == 200
    )
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 82

    left = client.delete(f"/activities/{act['id']}/join", headers=p_headers)
    assert left.status_code == 200
    assert left.json()["is_late_cancel"] is True
    assert client.get("/me", headers=p_headers).json()["reliability_score"] == 78

    logs = client.get("/me/credit-logs", headers=p_headers).json()
    assert logs[0]["event_type"] == "late_cancel"
    assert logs[0]["delta"] == -4
    assert logs[0]["score_after"] == 78


def test_search_combined_with_sport_campus_and_only_available(client, register, make_activity):
    org_headers, _ = register("beta_comb_org")
    p1_headers, _ = register("beta_comb_p1")
    p2_headers, _ = register("beta_comb_p2")

    full_match = make_activity(
        org_headers, sport="篮球", campus="旗山校区", title="夜间特训满员", capacity=2, hours=10
    )
    open_match = make_activity(
        org_headers, sport="篮球", campus="旗山校区", title="夜间特训开放", capacity=4, hours=12
    )
    make_activity(
        org_headers, sport="篮球", campus="铜盘校区", title="夜间特训异地", capacity=4, hours=14
    )

    client.post(f"/activities/{full_match['id']}/join", headers=p1_headers)
    client.post(f"/activities/{full_match['id']}/join", headers=p2_headers)

    result = client.get(
        "/activities",
        params={
            "q": "夜间特训",
            "sport": "篮球",
            "campus": "旗山校区",
            "only_available": "true",
        },
    ).json()
    assert [a["id"] for a in result] == [open_match["id"]]


def test_match_respects_limit_and_max_distance_km(client, register, make_activity):
    org_headers, _ = register("beta_md_org")
    seeker_headers, _ = register("beta_md_seeker")

    make_activity(
        org_headers, sport="篮球", title="近场局 1", latitude=26.0565, longitude=119.1966, hours=10
    )
    make_activity(
        org_headers, sport="篮球", title="近场局 2", latitude=26.0570, longitude=119.1970, hours=12
    )
    # ~11 km away
    make_activity(
        org_headers, sport="篮球", title="远场局", latitude=26.1565, longitude=119.1966, hours=14
    )

    resp = client.get(
        "/match",
        headers=seeker_headers,
        params={
            "sport": "篮球",
            "latitude": 26.0565,
            "longitude": 119.1966,
            "max_distance_km": 3.0,
            "limit": 1,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == 1
    assert body["items"][0]["activity"]["title"] == "近场局 1"


def test_match_parse_falls_back_to_user_profile_when_sentence_has_no_keywords(
    client, register, make_activity
):
    org_headers, _ = register("beta_fb_org")
    seeker_headers, _ = register(
        "beta_fb_seeker", campus="旗山校区", favorite_sports=["羽毛球"]
    )
    make_activity(org_headers, sport="羽毛球", campus="旗山校区", title="默认推荐羽毛球", hours=20)

    resp = client.get("/match/parse", headers=seeker_headers, params={"q": "随便找个活动玩玩"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["count"] == 1
    assert body["items"][0]["activity"]["title"] == "默认推荐羽毛球"

