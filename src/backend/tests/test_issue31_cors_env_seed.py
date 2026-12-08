"""Acceptance tests for Issue #31 -- CORS/env config and public demo seed."""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import config
import main as main_module
import seed_demo
from db import Base, get_db
from models import Sport

HOSTED_ORIGIN = "https://falcons-fzu-mu-se-group12.github.io"


def test_parse_cors_origins_and_bool_env(monkeypatch):
    assert config.parse_cors_origins(None) == ["*"]
    assert config.parse_cors_origins("") == ["*"]
    assert config.parse_cors_origins(" * ") == ["*"]
    assert config.parse_cors_origins(
        f" {HOSTED_ORIGIN}/ , http://127.0.0.1:5178/ "
    ) == [HOSTED_ORIGIN, "http://127.0.0.1:5178"]
    assert config.parse_cors_origins(" , ") == ["*"]

    monkeypatch.delenv("SPORTMATE_TEST_BOOL", raising=False)
    assert config.parse_bool_env("SPORTMATE_TEST_BOOL", False) is False
    assert config.parse_bool_env("SPORTMATE_TEST_BOOL", True) is True

    for truthy in ("1", "true", "TRUE", "Yes", "on"):
        monkeypatch.setenv("SPORTMATE_TEST_BOOL", truthy)
        assert config.parse_bool_env("SPORTMATE_TEST_BOOL") is True

    for falsy in ("0", "false", "no", "off", ""):
        monkeypatch.setenv("SPORTMATE_TEST_BOOL", falsy)
        assert config.parse_bool_env("SPORTMATE_TEST_BOOL", True) is False


def test_cors_headers_on_preflight_health_and_login(client):
    preflight = client.options(
        "/auth/login",
        headers={
            "Origin": HOSTED_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "*"

    health = client.get("/health", headers={"Origin": HOSTED_ORIGIN})
    assert health.status_code == 200
    assert health.headers.get("access-control-allow-origin") == "*"

    client.post(
        "/auth/register",
        json={
            "username": "cors_user",
            "password": "secret123",
            "nickname": "跨域测试",
        },
    )
    login = client.post(
        "/auth/login",
        headers={"Origin": HOSTED_ORIGIN},
        json={"username": "cors_user", "password": "secret123"},
    )
    assert login.status_code == 200
    assert login.headers.get("access-control-allow-origin") == "*"


def test_seed_demo_data_is_idempotent_and_usable_over_http():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(bind=engine)
    with TestingSession() as db:
        db.add_all(
            [
                Sport(name="篮球", icon="basketball", default_capacity=10),
                Sport(name="羽毛球", icon="badminton", default_capacity=4),
                Sport(name="跑步", icon="running", default_capacity=6),
            ]
        )
        db.commit()

    first = seed_demo.seed_demo_data(session_factory=TestingSession, init_schema=False)
    second = seed_demo.seed_demo_data(session_factory=TestingSession, init_schema=False)

    assert first == second
    assert first["users"] == len(seed_demo.DEMO_USERS)
    assert first["activities"] == len(seed_demo.DEMO_ACTIVITIES) + 1
    assert first["registrations"] == 3

    def override_get_db():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    app = main_module.app
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            for username in ("demo_org", "demo_lisi"):
                resp = test_client.post(
                    "/auth/login",
                    json={"username": username, "password": seed_demo.DEMO_PASSWORD},
                )
                assert resp.status_code == 200, resp.text
                token = resp.json()["access_token"]
                headers = {"Authorization": f"Bearer {token}"}

                activities = test_client.get("/activities").json()
                assert len(activities) >= len(seed_demo.DEMO_ACTIVITIES)

                reminders = test_client.get("/reminders", headers=headers)
                assert reminders.status_code == 200
                assert len(reminders.json()) >= 1
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
