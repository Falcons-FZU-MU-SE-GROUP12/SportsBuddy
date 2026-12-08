"""Application configuration.

All settings can be overridden through environment variables so the same image
can run locally, in Docker and on a PaaS such as Render.
"""

from __future__ import annotations

import os
from datetime import UTC, datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def parse_cors_origins(raw: str | None) -> list[str]:
    """Parse comma-separated CORS origins from environment configuration."""
    if not raw:
        return ["*"]
    stripped = raw.strip()
    if not stripped or stripped == "*":
        return ["*"]
    origins = [item.strip().rstrip("/") for item in stripped.split(",") if item.strip()]
    return origins or ["*"]


def parse_bool_env(name: str, default: bool = False) -> bool:
    """Read a boolean flag from environment variables."""
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def now_utc() -> datetime:
    """Single source of truth for 'now'.

    Always timezone-aware UTC. Comparing this against naive datetimes (which is
    what a client sends when it omits an offset) raises TypeError instead of
    silently producing a wrong answer, which is the failure mode we want.
    """
    return datetime.now(UTC)

# SQLite by default: zero-config, good enough for a campus pilot.
DATABASE_URL: str = os.getenv(
    "SPORTMATE_DATABASE_URL",
    f"sqlite:///{(BASE_DIR / 'data' / 'sportmate.db').as_posix()}",
)

# Tests use an in-memory database and never touch the token TTL below.
APP_NAME: str = "SportMate 校园运动组局平台"
APP_VERSION: str = "0.2.0-beta"

# Opaque session tokens are stored hashed; a plain token is only ever returned
# once, at login time.
TOKEN_TTL_DAYS: int = int(os.getenv("SPORTMATE_TOKEN_TTL_DAYS", "30"))

# Reliability score rules (Alpha Sprint issue #15). A new account starts at 80;
# the score is always clamped to [0, 100].
RELIABILITY_INITIAL: int = 80
RELIABILITY_MIN: int = 0
RELIABILITY_MAX: int = 100
RELIABILITY_COMPLETED_DELTA: int = 2   # successfully checking in
RELIABILITY_LATE_CANCEL_DELTA: int = -2
RELIABILITY_NO_SHOW_DELTA: int = -10

# A user below this score is temporarily blocked from joining new activities.
RELIABILITY_JOIN_THRESHOLD: int = 60

# Sign-ups must be cancelled at least this many minutes before start time,
# otherwise the cancellation counts as late.
LATE_CANCEL_WINDOW_MINUTES: int = 120

# Geofence radius (metres) used by check-in.
CHECKIN_RADIUS_METERS: int = 300

# Organiser-provided check-in code length.
CHECKIN_CODE_LENGTH: int = 4

# Public deployment & CORS / auto-seed / optional LLM configuration (#30 #31 #32).
CORS_ORIGINS: list[str] = parse_cors_origins(os.getenv("SPORTMATE_CORS_ORIGINS", "*"))
AUTO_SEED: bool = parse_bool_env("SPORTMATE_AUTO_SEED", False)

LLM_API_KEY: str = os.getenv("SPORTMATE_LLM_API_KEY", "").strip()
LLM_BASE_URL: str = os.getenv("SPORTMATE_LLM_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
LLM_MODEL: str = os.getenv("SPORTMATE_LLM_MODEL", "deepseek-chat").strip()
LLM_TIMEOUT_SECONDS: float = float(os.getenv("SPORTMATE_LLM_TIMEOUT_SECONDS", "4.0"))
