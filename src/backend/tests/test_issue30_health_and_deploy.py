"""Acceptance tests for Issue #30 -- Render blueprint and /health DB check."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import config

REPO_ROOT = Path(__file__).resolve().parents[3]
ROOT_RENDER = REPO_ROOT / "render.yaml"
BACKEND_RENDER = REPO_ROOT / "src" / "backend" / "render.yaml"


def test_health_endpoint_reports_db_status_and_counts(client):
    resp = client.get("/health")
    assert resp.status_code == 200, resp.text
    body = resp.json()

    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["app"] == config.APP_NAME
    assert body["version"] == config.APP_VERSION
    assert isinstance(body["auto_seed"], bool)
    assert body["counts"]["sports"] >= 2
    assert body["counts"]["users"] >= 0
    assert body["counts"]["activities"] >= 0
    # checked_at must be a valid ISO-8601 timestamp string
    datetime.fromisoformat(body["checked_at"])


def test_render_blueprints_exist_and_stay_in_sync():
    assert ROOT_RENDER.exists(), "root render.yaml is required for Render Blueprint deploy"
    assert BACKEND_RENDER.exists(), "src/backend/render.yaml must exist"

    root_text = ROOT_RENDER.read_text(encoding="utf-8")
    backend_text = BACKEND_RENDER.read_text(encoding="utf-8")
    assert root_text == backend_text

    for expected in (
        "rootDir: src/backend",
        "healthCheckPath: /health",
        "uvicorn main:app --host 0.0.0.0 --port $PORT",
        "SPORTMATE_CORS_ORIGINS",
        "SPORTMATE_AUTO_SEED",
    ):
        assert expected in root_text
