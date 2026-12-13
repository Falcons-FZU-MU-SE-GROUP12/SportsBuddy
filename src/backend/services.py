"""Domain services: auth, activities, sign-up loop, check-in, reviews, matching."""

from __future__ import annotations

import contextlib
import json
import math
import urllib.request
from collections import Counter
from datetime import UTC, datetime, timedelta, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import config
import security
from db import utcnow
from models import (
    Activity,
    ActivityStatus,
    CreditLog,
    Registration,
    RegistrationStatus,
    Review,
    SkillLevel,
    User,
    UserSession,
)
from schemas import MatchDraft, MatchItem, MatchQuery, MatchReason


class ServiceError(Exception):
    """Business-rule violation. ``status_code`` maps to the HTTP response."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres."""
    radius = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(d_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(a))


def clamp_score(value: int) -> int:
    return max(config.RELIABILITY_MIN, min(config.RELIABILITY_MAX, value))


def ensure_aware_utc(value: datetime) -> datetime:
    """Normalise an incoming timestamp to timezone-aware UTC.

    A naive value is assumed to already be UTC; an aware value is converted.
    This keeps client input (which may or may not carry an offset) from ever
    being silently compared against local time.
    """
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def refresh_activity_status(activity: Activity) -> Activity:
    """Keep ``status`` consistent with time and capacity.

    Terminal states (finished / cancelled) are never overwritten.
    """
    if activity.status in (ActivityStatus.finished, ActivityStatus.cancelled):
        return activity

    now = utcnow()
    if now >= activity.end_time:
        activity.status = ActivityStatus.finished
    elif now >= activity.start_time:
        activity.status = ActivityStatus.ongoing
    elif activity.joined_count >= activity.capacity:
        activity.status = ActivityStatus.full
    else:
        activity.status = ActivityStatus.open
    return activity


# --------------------------------------------------------------------------- #
# auth
# --------------------------------------------------------------------------- #
def register_user(db: Session, payload) -> User:
    exists = db.scalar(select(User).where(User.username == payload.username))
    if exists:
        raise ServiceError("用户名已被占用", 409)

    user = User(
        username=payload.username,
        password_hash=security.hash_password(payload.password),
        nickname=payload.nickname,
        campus=payload.campus,
        phone=payload.phone,
        skill_level=payload.skill_level,
        favorite_sports=",".join(payload.favorite_sports),
        reliability_score=config.RELIABILITY_INITIAL,
    )
    db.add(user)
    db.flush()
    _record_credit_log(db, user, "initial", 0, "新用户初始信用分")
    db.refresh(user)
    return user


def authenticate(db: Session, username: str, password: str) -> User:
    user = db.scalar(select(User).where(User.username == username))
    if not user or not security.verify_password(password, user.password_hash):
        raise ServiceError("用户名或密码错误", 401)
    if not user.is_active:
        raise ServiceError("账号已被禁用", 403)
    return user


def issue_token(db: Session, user: User) -> tuple[str, datetime]:
    raw = security.new_token()
    expires_at = utcnow() + timedelta(days=config.TOKEN_TTL_DAYS)
    db.add(
        UserSession(
            user_id=user.id,
            token_hash=security.token_digest(raw),
            expires_at=expires_at,
        )
    )
    db.commit()
    return raw, expires_at


def resolve_token(db: Session, raw_token: str) -> User | None:
    session = db.scalar(
        select(UserSession).where(UserSession.token_hash == security.token_digest(raw_token))
    )
    if not session or session.expires_at <= utcnow():
        return None
    user = db.get(User, session.user_id)
    if not user or not user.is_active:
        return None
    return user


def revoke_token(db: Session, raw_token: str) -> None:
    session = db.scalar(
        select(UserSession).where(UserSession.token_hash == security.token_digest(raw_token))
    )
    if session:
        db.delete(session)
        db.commit()


# --------------------------------------------------------------------------- #
# reliability & credit logs & user stats
# --------------------------------------------------------------------------- #
def _record_credit_log(
    db: Session,
    user: User,
    event_type: str,
    delta: int,
    reason: str,
    activity_id: int | None = None,
) -> CreditLog:
    log = CreditLog(
        user_id=user.id,
        activity_id=activity_id,
        event_type=event_type,
        delta=delta,
        score_after=user.reliability_score,
        reason=reason,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def list_credit_logs(db: Session, user_id: int, limit: int = 50) -> list[CreditLog]:
    return list(
        db.scalars(
            select(CreditLog)
            .where(CreditLog.user_id == user_id)
            .order_by(CreditLog.id.desc(), CreditLog.created_at.desc())
            .limit(limit)
        )
    )


def get_user_stats(db: Session, user: User) -> dict:
    organized = list(
        db.scalars(select(Activity).where(Activity.organizer_id == user.id))
    )
    joined = list(
        db.scalars(
            select(Activity)
            .join(Registration, Registration.activity_id == Activity.id)
            .where(
                Registration.user_id == user.id,
                Registration.status != RegistrationStatus.cancelled,
            )
        )
    )
    unique_activities = {activity.id: activity for activity in organized + joined}
    sport_counts = Counter(activity.sport for activity in unique_activities.values())
    sport_breakdown = [
        {"sport": sport, "count": count}
        for sport, count in sorted(sport_counts.items(), key=lambda item: (-item[1], item[0]))
    ]

    completed = user.completed_count
    no_show = user.no_show_count
    total_decided = completed + no_show
    attendance_rate = 100.0 if total_decided == 0 else round(completed / total_decided * 100, 1)

    review_average, review_count = review_summary(db, user.id)
    upcoming_reminders_count = len(list_reminders(db, user))

    return {
        "organized_count": len(organized),
        "joined_count": len(joined),
        "completed_count": completed,
        "no_show_count": no_show,
        "attendance_rate": attendance_rate,
        "review_average": review_average,
        "review_count": review_count,
        "reliability_score": user.reliability_score,
        "upcoming_reminders_count": upcoming_reminders_count,
        "sport_breakdown": sport_breakdown,
    }


def recalculate_reliability(db: Session, user: User) -> int:
    """Recompute the score from the user's whole participation history.

    Deterministic, so it can be re-run at any time to repair drift:
        score = 80 + 2*check_ins - 2*late_cancels - 10*no_shows, clamped [0, 100]

    A registration counts as a check-in from the moment the user checks in and
    keeps counting after the organiser confirms attendance. That way the +2 is
    granted exactly once and is not lost when ``checked_in`` becomes ``attended``.
    """
    check_ins = (
        db.scalar(
            select(func.count(Registration.id)).where(
                Registration.user_id == user.id,
                Registration.status.in_(
                    (RegistrationStatus.checked_in, RegistrationStatus.attended)
                ),
            )
        )
        or 0
    )
    attended = (
        db.scalar(
            select(func.count(Registration.id)).where(
                Registration.user_id == user.id,
                Registration.status == RegistrationStatus.attended,
            )
        )
        or 0
    )
    no_shows = (
        db.scalar(
            select(func.count(Registration.id)).where(
                Registration.user_id == user.id,
                Registration.status == RegistrationStatus.no_show,
            )
        )
        or 0
    )
    late_cancels = (
        db.scalar(
            select(func.count(Registration.id)).where(
                Registration.user_id == user.id,
                Registration.status == RegistrationStatus.cancelled,
                Registration.is_late_cancel.is_(True),
            )
        )
        or 0
    )

    # ``completed_count`` tracks confirmed attendance, not raw check-ins.
    user.completed_count = attended
    user.no_show_count = no_shows
    user.reliability_score = clamp_score(
        config.RELIABILITY_INITIAL
        + config.RELIABILITY_COMPLETED_DELTA * check_ins
        + config.RELIABILITY_LATE_CANCEL_DELTA * late_cancels
        + config.RELIABILITY_NO_SHOW_DELTA * no_shows
    )
    db.commit()
    return user.reliability_score


# --------------------------------------------------------------------------- #
# activities
# --------------------------------------------------------------------------- #
def create_activity(db: Session, organizer: User, payload) -> Activity:
    # Store naive UTC so every comparison in this module is like-for-like.
    start_utc = ensure_aware_utc(payload.start_time).replace(tzinfo=None)
    end_utc = ensure_aware_utc(payload.end_time).replace(tzinfo=None)

    if start_utc <= utcnow():
        raise ServiceError("开始时间必须晚于当前时间")
    if end_utc <= start_utc:
        raise ServiceError("结束时间必须晚于开始时间")

    activity = Activity(
        organizer_id=organizer.id,
        title=payload.title,
        sport=payload.sport,
        description=payload.description,
        campus=payload.campus,
        location=payload.location,
        latitude=payload.latitude,
        longitude=payload.longitude,
        start_time=start_utc,
        end_time=end_utc,
        skill_level=payload.skill_level,
        capacity=payload.capacity,
        gender_limit=payload.gender_limit,
        fee=payload.fee,
        status=ActivityStatus.open,
        checkin_code=security.new_checkin_code(config.CHECKIN_CODE_LENGTH),
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


def list_activities(
    db: Session,
    *,
    q: str | None = None,
    sport: str | None = None,
    campus: str | None = None,
    skill_level: SkillLevel | None = None,
    status: ActivityStatus | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    only_available: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> list[Activity]:
    stmt = select(Activity)

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                Activity.title.ilike(pattern),
                Activity.location.ilike(pattern),
                Activity.description.ilike(pattern),
                Activity.sport.ilike(pattern),
            )
        )
    if sport:
        stmt = stmt.where(Activity.sport == sport)
    if campus:
        stmt = stmt.where(Activity.campus == campus)
    if skill_level and skill_level is not SkillLevel.any:
        # "any" activities accept every level, so include them as well.
        stmt = stmt.where(
            or_(Activity.skill_level == skill_level, Activity.skill_level == SkillLevel.any)
        )
    if date_from:
        stmt = stmt.where(
            Activity.start_time >= ensure_aware_utc(date_from).replace(tzinfo=None)
        )
    if date_to:
        stmt = stmt.where(
            Activity.start_time <= ensure_aware_utc(date_to).replace(tzinfo=None)
        )

    stmt = stmt.order_by(Activity.start_time.asc())
    if only_available or status is not None:
        # Refresh time-based statuses (open -> ongoing -> finished) BEFORE
        # filtering by status/availability and applying offset & limit so stale
        # DB rows never leak into ?status=open or get missed by ?status=finished.
        activities = list(db.scalars(stmt))
        for activity in activities:
            refresh_activity_status(activity)
        if status is not None:
            activities = [a for a in activities if a.status is status]
        if only_available:
            activities = [
                a
                for a in activities
                if a.status in (ActivityStatus.open, ActivityStatus.ongoing)
                and a.slots_left > 0
            ]
        db.commit()
        return activities[offset : offset + limit]

    activities = list(db.scalars(stmt.limit(limit).offset(offset)))
    for activity in activities:
        refresh_activity_status(activity)
    db.commit()
    return activities


def get_activity(db: Session, activity_id: int) -> Activity:
    activity = db.get(Activity, activity_id)
    if not activity:
        raise ServiceError("活动不存在", 404)
    refresh_activity_status(activity)
    db.commit()
    return activity


def update_activity(db: Session, activity: Activity, actor: User, payload) -> Activity:
    if activity.organizer_id != actor.id:
        raise ServiceError("只有发起人可以修改活动", 403)
    if activity.status in (ActivityStatus.finished, ActivityStatus.cancelled):
        raise ServiceError("已结束或已取消的活动不能修改")

    data = payload.model_dump(exclude_unset=True)
    if "capacity" in data and data["capacity"] < activity.joined_count:
        raise ServiceError(f"已有人报名 {activity.joined_count} 人，容量不能小于该数量")

    for key in ("start_time", "end_time"):
        if key in data and data[key] is not None:
            data[key] = ensure_aware_utc(data[key]).replace(tzinfo=None)

    new_start = data.get("start_time", activity.start_time)
    new_end = data.get("end_time", activity.end_time)
    if new_end <= new_start:
        raise ServiceError("结束时间必须晚于开始时间")

    for key, value in data.items():
        setattr(activity, key, value)

    refresh_activity_status(activity)
    db.commit()
    db.refresh(activity)
    return activity


def cancel_activity(db: Session, activity: Activity, actor: User) -> Activity:
    if activity.organizer_id != actor.id:
        raise ServiceError("只有发起人可以取消活动", 403)
    if activity.status is ActivityStatus.cancelled:
        raise ServiceError("活动已经取消")
    if activity.status is ActivityStatus.finished:
        raise ServiceError("已结束的活动不能取消")

    activity.status = ActivityStatus.cancelled
    for registration in activity.active_registrations:
        registration.status = RegistrationStatus.cancelled
    db.commit()
    db.refresh(activity)
    return activity


def my_activities(db: Session, user: User) -> dict[str, list[Activity]]:
    """Organised and joined activities for the '我的' page."""
    organized = list(
        db.scalars(
            select(Activity)
            .where(Activity.organizer_id == user.id)
            .order_by(Activity.start_time.desc())
        )
    )
    joined = list(
        db.scalars(
            select(Activity)
            .join(Registration, Registration.activity_id == Activity.id)
            .where(
                Registration.user_id == user.id,
                Registration.status != RegistrationStatus.cancelled,
            )
            .order_by(Activity.start_time.desc())
        )
    )
    for activity in organized + joined:
        refresh_activity_status(activity)
    db.commit()
    return {"organized": organized, "joined": joined}


def list_reminders(
    db: Session,
    user: User,
    *,
    within_hours: int | None = None,
    limit: int = 50,
) -> list[Activity]:
    """Upcoming, active activities the user is involved in (issue #16 / #33).

    "Involved in" means the user organises it or holds a non-cancelled
    registration. Past, cancelled, and already-finished activities are
    excluded, and the result is ordered by soonest start first.
    """
    now = utcnow()
    horizon = now + timedelta(hours=within_hours) if within_hours is not None else None
    excluded_statuses = (ActivityStatus.cancelled, ActivityStatus.finished)

    joined_conds = [
        Registration.user_id == user.id,
        Registration.status != RegistrationStatus.cancelled,
        Activity.start_time > now,
        Activity.status.notin_(excluded_statuses),
    ]
    org_conds = [
        Activity.organizer_id == user.id,
        Activity.start_time > now,
        Activity.status.notin_(excluded_statuses),
    ]
    if horizon is not None:
        joined_conds.append(Activity.start_time <= horizon)
        org_conds.append(Activity.start_time <= horizon)

    joined = db.scalars(
        select(Activity)
        .join(Registration, Registration.activity_id == Activity.id)
        .where(*joined_conds)
    ).all()
    organized = db.scalars(select(Activity).where(*org_conds)).all()
    unique = {activity.id: activity for activity in list(organized) + list(joined)}
    ordered = sorted(unique.values(), key=lambda activity: activity.start_time)
    return ordered[:limit]


# --------------------------------------------------------------------------- #
# registration loop
# --------------------------------------------------------------------------- #
def _skill_compatible(activity_level: SkillLevel, user_level: SkillLevel) -> bool:
    if activity_level is SkillLevel.any or user_level is SkillLevel.any:
        return True
    return activity_level is user_level


def _lock_activity_for_write(db: Session, activity_id: int) -> None:
    """Serialize concurrent sign-ups for one activity.

    SQLite has no row-level locking, so its lock is taken globally by the
    ``BEGIN IMMEDIATE`` transaction opener in ``db.py`` — this helper is a no-op
    there. On Postgres it locks just this activity's row with ``FOR UPDATE`` so
    two joins for the same activity cannot both pass the capacity check.
    """
    if db.get_bind().dialect.name == "postgresql":
        db.execute(
            select(Activity.id).where(Activity.id == activity_id).with_for_update()
        )


def join_activity(db: Session, activity: Activity, user: User, note: str = "") -> Registration:
    if activity.status is ActivityStatus.cancelled:
        raise ServiceError("活动已取消")
    if activity.status is ActivityStatus.finished:
        raise ServiceError("活动已结束")
    if utcnow() >= activity.start_time:
        raise ServiceError("活动已开始，无法报名")
    if activity.organizer_id == user.id:
        raise ServiceError("你是发起人，无需报名")

    if user.reliability_score < config.RELIABILITY_JOIN_THRESHOLD:
        raise ServiceError(
            f"信用分 {user.reliability_score} 低于 {config.RELIABILITY_JOIN_THRESHOLD}，"
            "暂时无法报名新活动，请先完成已报名的活动",
            403,
        )

    if not _skill_compatible(activity.skill_level, user.skill_level):
        raise ServiceError(
            f"该活动要求 {activity.skill_level.value} 水平，与你的水平不匹配"
        )

    # First statement inside the critical section: on SQLite this begins an
    # IMMEDIATE transaction and takes the write lock; on Postgres it locks the
    # activity row. Every read below therefore sees committed state, never a
    # stale snapshot, closing the check-capacity-then-insert race (DEF-01).
    _lock_activity_for_write(db, activity.id)

    existing = db.scalar(
        select(Registration).where(
            Registration.activity_id == activity.id, Registration.user_id == user.id
        )
    )
    if existing and existing.status is not RegistrationStatus.cancelled:
        raise ServiceError("你已经报名过该活动", 409)

    active_count = db.scalar(
        select(func.count())
        .select_from(Registration)
        .where(
            Registration.activity_id == activity.id,
            Registration.status.in_(
                (
                    RegistrationStatus.registered,
                    RegistrationStatus.checked_in,
                    RegistrationStatus.attended,
                )
            ),
        )
    )
    if active_count >= activity.capacity:
        raise ServiceError("活动已满员", 409)

    if existing:  # re-joining after cancelling
        existing.status = RegistrationStatus.registered
        existing.note = note
        existing.is_late_cancel = False
        registration = existing
    else:
        registration = Registration(
            activity_id=activity.id,
            user_id=user.id,
            status=RegistrationStatus.registered,
            note=note,
        )
        db.add(registration)

    db.flush()
    # Derive the status from the authoritative head count, not the relationship
    # cache loaded earlier in the request.
    activity.status = (
        ActivityStatus.full
        if active_count + 1 >= activity.capacity
        else ActivityStatus.open
    )
    try:
        db.commit()
    except IntegrityError:
        # The (activity_id, user_id) unique constraint fired: another request
        # won the race for this exact user. Report it as a plain duplicate.
        db.rollback()
        raise ServiceError("你已经报名过该活动", 409) from None
    db.refresh(registration)
    return registration


def leave_activity(db: Session, activity: Activity, user: User) -> Registration:
    # Refresh time-based status first so stale DB rows whose start/end time
    # already elapsed cannot bypass cancellation guards (DEF-10 / Issue #39).
    refresh_activity_status(activity)
    now = utcnow()
    if activity.status is ActivityStatus.cancelled:
        raise ServiceError("活动已取消，无法取消报名", 409)
    if activity.status is ActivityStatus.finished:
        raise ServiceError("活动已结束，无法取消报名", 409)
    if activity.status is ActivityStatus.ongoing or now >= activity.start_time:
        raise ServiceError("活动已开始，无法取消报名", 409)

    registration = db.scalar(
        select(Registration).where(
            Registration.activity_id == activity.id, Registration.user_id == user.id
        )
    )
    if not registration or registration.status is RegistrationStatus.cancelled:
        raise ServiceError("你还没有报名该活动", 404)
    if registration.status in (RegistrationStatus.attended, RegistrationStatus.no_show):
        raise ServiceError("考勤已记录，无法取消", 409)

    was_checked_in = registration.status is RegistrationStatus.checked_in
    before_score = user.reliability_score

    activity_start = activity.start_time
    within_window = (
        now < activity_start
        and now > activity_start - timedelta(minutes=config.LATE_CANCEL_WINDOW_MINUTES)
    )
    registration.status = RegistrationStatus.cancelled
    registration.is_late_cancel = within_window
    db.flush()

    # Recompute rather than applying a delta: this keeps an early cancellation
    # neutral and correctly revokes the +2 if a checked-in user backs out.
    after_score = recalculate_reliability(db, user)
    delta = after_score - before_score
    if within_window and was_checked_in:
        _record_credit_log(
            db,
            user,
            "late_cancel",
            delta,
            f"签到后临近取消「{activity.title}」",
            activity_id=activity.id,
        )
    elif within_window:
        _record_credit_log(
            db,
            user,
            "late_cancel",
            delta,
            f"临近开始取消报名「{activity.title}」",
            activity_id=activity.id,
        )
    elif was_checked_in:
        _record_credit_log(
            db,
            user,
            "revoke_checkin",
            delta,
            f"签到后取消报名「{activity.title}」",
            activity_id=activity.id,
        )

    refresh_activity_status(activity)
    db.commit()
    db.refresh(registration)
    return registration


def check_in(
    db: Session,
    activity: Activity,
    user: User,
    *,
    code: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> tuple[Registration, str, float | None, str]:
    registration = db.scalar(
        select(Registration).where(
            Registration.activity_id == activity.id, Registration.user_id == user.id
        )
    )
    if not registration or registration.status is RegistrationStatus.cancelled:
        raise ServiceError("你还没有报名该活动", 404)
    if registration.status in (RegistrationStatus.attended, RegistrationStatus.no_show):
        raise ServiceError("考勤已记录，无法重复签到")
    if registration.status is RegistrationStatus.checked_in:
        raise ServiceError("你已经签到过了", 409)

    distance: float | None = None
    method = ""

    if code:
        if not activity.checkin_code:
            raise ServiceError("该活动未生成签到码")
        if code.strip() != activity.checkin_code:
            raise ServiceError("签到码错误", 403)
        method = "code"
    else:
        if activity.latitude is None or activity.longitude is None:
            raise ServiceError("该活动未设置坐标，请使用签到码签到")
        assert latitude is not None and longitude is not None
        distance = haversine_m(latitude, longitude, activity.latitude, activity.longitude)
        if distance > config.CHECKIN_RADIUS_METERS:
            raise ServiceError(
                f"你距离活动地点约 {distance:.0f} 米，超出 "
                f"{config.CHECKIN_RADIUS_METERS} 米签到范围",
                403,
            )
        method = "geo"

    before_score = user.reliability_score
    registration.status = RegistrationStatus.checked_in
    registration.checked_in_at = utcnow()
    registration.checkin_method = method
    registration.checkin_distance_m = distance
    db.commit()
    db.refresh(registration)

    # Check-in earns the +2 immediately (issue #15); the recompute reads the
    # checked_in status that was just persisted.
    after_score = recalculate_reliability(db, user)
    _record_credit_log(
        db,
        user,
        "checkin",
        after_score - before_score,
        f"按时签到「{activity.title}」",
        activity_id=activity.id,
    )

    message = "签到成功" + (f"（距离 {distance:.0f} 米）" if distance is not None else "")
    return registration, method, distance, message  # type: ignore[return-value]


def record_attendance(
    db: Session, activity: Activity, actor: User, attended_ids: list[int]
) -> dict:
    """Organiser closes the loop: who showed up, who flaked."""
    if activity.organizer_id != actor.id:
        raise ServiceError("只有发起人可以记录考勤", 403)
    if activity.status not in (
        ActivityStatus.ongoing,
        ActivityStatus.finished,
        ActivityStatus.full,
        ActivityStatus.open,
    ):
        raise ServiceError("当前状态不能记录考勤")

    registrations = {
        r.user_id: r
        for r in activity.registrations
        if r.status
        in (RegistrationStatus.registered, RegistrationStatus.checked_in)
    }

    unknown = [uid for uid in attended_ids if uid not in registrations]
    if unknown:
        raise ServiceError(f"以下用户未报名该活动: {unknown}")

    attended_set = set(attended_ids)
    result_attended: list[int] = []
    result_no_show: list[int] = []
    changes: dict[str, int] = {}

    for user_id, registration in registrations.items():
        user = db.get(User, user_id)
        assert user is not None

        if user_id in attended_set:
            registration.status = RegistrationStatus.attended
            result_attended.append(user_id)
        else:
            registration.status = RegistrationStatus.no_show
            result_no_show.append(user_id)

    # Flush the status changes first: recalculate_reliability counts rows from
    # the database, so it must see the values written above.
    db.flush()

    for user_id in list(registrations):
        user = db.get(User, user_id)
        assert user is not None
        before = user.completed_count, user.no_show_count, user.reliability_score
        recalculate_reliability(db, user)  # commits
        after = user.completed_count, user.no_show_count, user.reliability_score
        if after[2] != before[2]:
            delta = after[2] - before[2]
            changes[str(user_id)] = delta
            if user_id not in attended_set:
                _record_credit_log(
                    db,
                    user,
                    "no_show",
                    delta,
                    f"活动爽约「{activity.title}」",
                    activity_id=activity.id,
                )
            else:
                _record_credit_log(
                    db,
                    user,
                    "checkin",
                    delta,
                    f"考勤确认到场「{activity.title}」",
                    activity_id=activity.id,
                )

    # DEF-04 fix: the organiser must NOT be auto-marked as attended. Only
    # registered participants ticked in ``attended_ids`` count toward the head
    # count and earn credit, so the activity can never exceed its capacity and
    # the organiser's credit is not inflated for merely running the event.
    activity.status = ActivityStatus.finished
    db.commit()

    return {
        "activity_id": activity.id,
        "attended": result_attended,
        "no_show": result_no_show,
        "score_changes": changes,
    }


# --------------------------------------------------------------------------- #
# reviews
# --------------------------------------------------------------------------- #
def create_review(db: Session, activity: Activity, reviewer: User, payload) -> Review:
    if activity.status is not ActivityStatus.finished:
        raise ServiceError("活动结束后才能评价")
    if payload.reviewee_id == reviewer.id:
        raise ServiceError("不能评价自己")

    def was_there(user_id: int) -> bool:
        # The organiser is present by definition and is treated as attended
        # (record_attendance also writes a registration row for them).
        if user_id == activity.organizer_id:
            return True
        registration = db.scalar(
            select(Registration).where(
                Registration.activity_id == activity.id, Registration.user_id == user_id
            )
        )
        return bool(registration and registration.status is RegistrationStatus.attended)

    if not was_there(reviewer.id):
        raise ServiceError("只有实际到场的参与者可以评价", 403)
    if not was_there(payload.reviewee_id):
        raise ServiceError("对方没有到场，无法评价", 403)

    existing = db.scalar(
        select(Review).where(
            Review.activity_id == activity.id,
            Review.reviewer_id == reviewer.id,
            Review.reviewee_id == payload.reviewee_id,
        )
    )
    if existing:
        raise ServiceError("你已经评价过对方了", 409)

    review = Review(
        activity_id=activity.id,
        reviewer_id=reviewer.id,
        reviewee_id=payload.reviewee_id,
        score=payload.score,
        tags=",".join(payload.tags),
        comment=payload.comment,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


def list_reviews_for_user(db: Session, user_id: int, limit: int = 50) -> list[Review]:
    return list(
        db.scalars(
            select(Review)
            .where(Review.reviewee_id == user_id)
            .order_by(Review.created_at.desc())
            .limit(limit)
        )
    )


def review_summary(db: Session, user_id: int) -> tuple[float | None, int]:
    row = db.execute(
        select(func.avg(Review.score), func.count(Review.id)).where(
            Review.reviewee_id == user_id
        )
    ).one()
    average, count = row
    return (round(float(average), 2) if average is not None else None), int(count or 0)


# --------------------------------------------------------------------------- #
# matching engine
# --------------------------------------------------------------------------- #
WEIGHT_SPORT = 40.0
WEIGHT_TIME = 25.0
WEIGHT_SKILL = 15.0
WEIGHT_CAMPUS = 10.0
WEIGHT_DISTANCE = 20.0
WEIGHT_RELIABILITY = 10.0
WEIGHT_FAVORITE = 8.0


def match_activities(
    db: Session,
    query: MatchQuery,
    *,
    exclude_organizer_id: int | None = None,
    exclude_joined_user_id: int | None = None,
    user_favorite_sports: list[str] | None = None,
) -> list[MatchItem]:
    """Rank joinable activities against a structured request.

    Weights favour hard constraints (sport) and then convenience (time,
    distance), which mirrors how students actually choose a game to join.
    """
    now = utcnow()
    stmt = select(Activity).where(
        Activity.status.in_([ActivityStatus.open, ActivityStatus.full]),
        Activity.start_time > now,
    )

    # Client-supplied timestamps may carry an offset; normalise them so every
    # comparison below is naive-UTC against naive-UTC.
    if query.available_from is not None:
        query.available_from = ensure_aware_utc(query.available_from).replace(tzinfo=None)
    if query.available_to is not None:
        query.available_to = ensure_aware_utc(query.available_to).replace(tzinfo=None)

    candidates = list(db.scalars(stmt.order_by(Activity.start_time.asc()).limit(200)))
    favorite_set = set(user_favorite_sports or [])

    joined_ids: set[int] = set()
    if exclude_joined_user_id is not None:
        joined_ids = set(
            db.scalars(
                select(Registration.activity_id).where(
                    Registration.user_id == exclude_joined_user_id,
                    Registration.status != RegistrationStatus.cancelled,
                )
            )
        )

    items: list[MatchItem] = []
    for activity in candidates:
        refresh_activity_status(activity)
        if activity.status not in (ActivityStatus.open, ActivityStatus.full):
            continue
        if exclude_organizer_id is not None and activity.organizer_id == exclude_organizer_id:
            continue
        if activity.id in joined_ids:
            continue

        score = 0.0
        reason = MatchReason(slots_left=activity.slots_left)

        # 1. sport (hard preference)
        if query.sport:
            if activity.sport == query.sport:
                score += WEIGHT_SPORT
                reason.sport = True
            else:
                continue  # a different sport is not a match at all
        else:
            score += WEIGHT_SPORT * 0.5
            if activity.sport in favorite_set:
                score += WEIGHT_FAVORITE
                reason.favorite_match = True

        # 2. time window overlap
        if query.available_from or query.available_to:
            window_start = query.available_from or activity.start_time
            window_end = query.available_to or activity.end_time
            if activity.start_time < window_end and activity.end_time > window_start:
                score += WEIGHT_TIME
                reason.time = True
            else:
                continue  # outside the only free slot the student has
        else:
            score += WEIGHT_TIME * 0.5

        # 3. skill level
        if query.skill_level and query.skill_level is not SkillLevel.any:
            if activity.skill_level in (query.skill_level, SkillLevel.any):
                score += WEIGHT_SKILL
                reason.skill = True
        else:
            score += WEIGHT_SKILL * 0.5

        # 4. campus
        if query.campus and activity.campus == query.campus:
            score += WEIGHT_CAMPUS
            reason.campus = True

        # 5. distance
        if (
            query.latitude is not None
            and query.longitude is not None
            and activity.latitude is not None
            and activity.longitude is not None
        ):
            distance_km = (
                haversine_m(
                    query.latitude, query.longitude, activity.latitude, activity.longitude
                )
                / 1000.0
            )
            reason.distance_km = round(distance_km, 2)
            if query.max_distance_km is not None and distance_km > query.max_distance_km:
                continue
            score += WEIGHT_DISTANCE * (1.0 / (1.0 + distance_km))

        # 6. organizer reliability bonus
        organizer_score = activity.organizer.reliability_score if activity.organizer else 0
        if organizer_score >= config.RELIABILITY_INITIAL:
            reason.organizer_reliable = True
            score += WEIGHT_RELIABILITY * (organizer_score / float(config.RELIABILITY_MAX))

        # Prefer activities that still need people, and punish near-full ones.
        if activity.slots_left > 0:
            score += 2.0
        else:
            score -= 5.0

        parts: list[str] = []
        if reason.sport:
            parts.append(f"项目匹配({activity.sport})")
        elif reason.favorite_match:
            parts.append(f"常玩项目({activity.sport})")
        if reason.time:
            parts.append("时间契合")
        if reason.skill:
            parts.append("水平相符")
        if reason.campus:
            parts.append("同校区")
        if reason.distance_km is not None:
            parts.append(f"距离{reason.distance_km}km")
        if reason.organizer_reliable:
            parts.append(f"高信用发起人({organizer_score}分)")
        if reason.slots_left > 0:
            parts.append(f"余{reason.slots_left}位")
        reason.explanation = " · ".join(parts) if parts else "推荐活动"

        items.append(MatchItem(activity=activity, score=round(score, 2), reason=reason))

    items.sort(key=lambda item: (-item.score, item.activity.start_time))
    return items[: query.limit]


# --------------------------------------------------------------------------- #
# natural-language request parsing (one-sentence entry point)
# --------------------------------------------------------------------------- #
CHINA_TZ = timezone(timedelta(hours=8))

SPORT_KEYWORDS = {
    "篮球": "篮球",
    "羽毛球": "羽毛球", "羽球": "羽毛球",
    "足球": "足球", "踢球": "足球",
    "乒乓球": "乒乓球", "乒球": "乒乓球",
    "网球": "网球",
    "跑步": "跑步", "夜跑": "跑步", "晨跑": "跑步",
    "徒步": "徒步", "爬山": "徒步",
    "骑行": "骑行", "骑车": "骑行",
    "健身房": "健身", "健身": "健身", "撸铁": "健身",
    "排球": "排球",
    "打球": "篮球", "ball": "篮球",
}
CAMPUS_KEYWORDS = {
    "旗山校区": "旗山校区", "旗山": "旗山校区",
    "铜盘校区": "铜盘校区", "铜盘": "铜盘校区",
    "怡山校区": "怡山校区", "怡山": "怡山校区",
    "泉港校区": "泉港校区", "泉港": "泉港校区",
    "厦门工艺美院": "厦门工艺美院",
}
SKILL_KEYWORDS = {
    "新手": SkillLevel.beginner,
    "入门": SkillLevel.beginner,
    "零基础": SkillLevel.beginner,
    "娱乐": SkillLevel.beginner,
    "小白": SkillLevel.beginner,
    "萌新": SkillLevel.beginner,
    "会打": SkillLevel.intermediate,
    "一般": SkillLevel.intermediate,
    "熟练": SkillLevel.advanced,
    "竞技": SkillLevel.advanced,
    "高手": SkillLevel.advanced,
    "大神": SkillLevel.advanced,
}

_PERIOD_HOURS: dict[str, tuple[int, int]] = {
    "上午": (6, 12),
    "下午": (12, 18),
    "晚上": (18, 24),
}


def _parse_time_hint(text: str, now_cn: datetime) -> dict:
    """Extract Chinese day/period expressions into UTC window + label."""
    day_start = now_cn.replace(hour=0, minute=0, second=0, microsecond=0)

    # Compound single-token phrases first.
    if "今晚" in text:
        start_cn = day_start + timedelta(hours=18)
        end_cn = day_start + timedelta(days=1)
        return {
            "available_from": start_cn.astimezone(UTC),
            "available_to": end_cn.astimezone(UTC),
            "time_hint": "今晚",
        }
    if "明晚" in text:
        start_cn = day_start + timedelta(days=1, hours=18)
        end_cn = day_start + timedelta(days=2)
        return {
            "available_from": start_cn.astimezone(UTC),
            "available_to": end_cn.astimezone(UTC),
            "time_hint": "明晚",
        }

    period_label: str | None = None
    for label in ("上午", "下午", "晚上"):
        if label in text:
            period_label = label
            break

    if "周末" in text:
        weekday = now_cn.weekday()  # Mon=0 .. Sun=6
        if weekday <= 4:
            sat_start = day_start + timedelta(days=5 - weekday)
            sun_end = sat_start + timedelta(days=2)
        elif weekday == 5:
            sat_start = day_start
            sun_end = day_start + timedelta(days=2)
        else:
            sat_start = day_start
            sun_end = day_start + timedelta(days=1)
        hint = f"周末{period_label}" if period_label else "周末"
        return {
            "available_from": sat_start.astimezone(UTC),
            "available_to": sun_end.astimezone(UTC),
            "time_hint": hint,
        }

    day_offset: int | None = None
    day_label: str | None = None
    for label, offset in (("今天", 0), ("明天", 1), ("后天", 2)):
        if label in text:
            day_label = label
            day_offset = offset
            break

    if day_offset is not None and day_label is not None:
        base = day_start + timedelta(days=day_offset)
        if period_label:
            h_start, h_end = _PERIOD_HOURS[period_label]
            start_cn = base + timedelta(hours=h_start)
            end_cn = base + timedelta(hours=h_end)
            hint = f"{day_label}{period_label}"
        else:
            start_cn = base
            end_cn = base + timedelta(days=1)
            hint = day_label
        return {
            "available_from": start_cn.astimezone(UTC),
            "available_to": end_cn.astimezone(UTC),
            "time_hint": hint,
        }

    if period_label:
        h_start, h_end = _PERIOD_HOURS[period_label]
        start_cn = day_start + timedelta(hours=h_start)
        end_cn = day_start + timedelta(hours=h_end)
        if end_cn <= now_cn:
            start_cn += timedelta(days=1)
            end_cn += timedelta(days=1)
        return {
            "available_from": start_cn.astimezone(UTC),
            "available_to": end_cn.astimezone(UTC),
            "time_hint": period_label,
        }

    return {}


def parse_natural_language(text: str, *, now: datetime | None = None) -> dict:
    """Best-effort extraction of structured filters from one Chinese sentence.

    Kept deliberately simple and explainable: an LLM can replace this later
    without touching the matching engine, because the output contract is the
    ``MatchQuery`` shape.
    """
    result: dict = {}

    for keyword, sport in SPORT_KEYWORDS.items():
        if keyword in text:
            result["sport"] = sport
            break

    for keyword, campus in CAMPUS_KEYWORDS.items():
        if keyword in text:
            result["campus"] = campus
            break

    for keyword, level in SKILL_KEYWORDS.items():
        if keyword in text:
            result["skill_level"] = level
            break

    ref_now = ensure_aware_utc(now).astimezone(CHINA_TZ) if now is not None else datetime.now(
        CHINA_TZ
    )
    result.update(_parse_time_hint(text, ref_now))

    return result


_ALLOWED_SPORTS = set(SPORT_KEYWORDS.values())
_ALLOWED_CAMPUSES = set(CAMPUS_KEYWORDS.values())


def _parse_with_llm(text: str, now_cn: datetime) -> dict | None:
    """Optionally enrich NL parsing via an OpenAI-compatible chat endpoint.

    Returns ``None`` immediately when no API key is configured or on any
    network/timeout/schema failure so callers always fall back cleanly.
    """
    if not config.LLM_API_KEY:
        return None

    system_prompt = (
        "You extract campus sports intent from Chinese text. "
        "Reply with strict JSON only containing keys: "
        "sport, campus, skill_level (beginner|intermediate|advanced|any|null), "
        "time_hint (今晚|明晚|周末|今天|明天|后天|上午|下午|晚上|null), explanation."
    )
    body = json.dumps(
        {
            "model": config.LLM_MODEL,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text},
            ],
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        f"{config.LLM_BASE_URL}/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {config.LLM_API_KEY}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=config.LLM_TIMEOUT_SECONDS) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
        content = raw["choices"][0]["message"]["content"]
        parsed = json.loads(content)
        if not isinstance(parsed, dict):
            return None
    except Exception:
        return None

    cleaned: dict = {}
    sport = parsed.get("sport")
    if isinstance(sport, str):
        sport = SPORT_KEYWORDS.get(sport.strip(), sport.strip())
        if sport in _ALLOWED_SPORTS:
            cleaned["sport"] = sport

    campus = parsed.get("campus")
    if isinstance(campus, str):
        campus = CAMPUS_KEYWORDS.get(campus.strip(), campus.strip())
        if campus in _ALLOWED_CAMPUSES:
            cleaned["campus"] = campus

    skill = parsed.get("skill_level")
    if isinstance(skill, str):
        with contextlib.suppress(ValueError):
            cleaned["skill_level"] = SkillLevel(skill.strip())

    hint = parsed.get("time_hint")
    if isinstance(hint, str) and hint.strip():
        cleaned.update(_parse_time_hint(hint.strip(), now_cn))

    explanation = parsed.get("explanation")
    if isinstance(explanation, str) and explanation.strip():
        cleaned["explanation"] = explanation.strip()[:120]

    return cleaned


def parse_sentence_with_fallback(
    text: str,
    *,
    now: datetime | None = None,
    use_llm: bool = True,
) -> tuple[dict, str, bool, str]:
    """Parse a natural-language request with optional LLM enrichment and safe fallback."""
    rule_parsed = parse_natural_language(text, now=now)
    if not use_llm or not config.LLM_API_KEY:
        return rule_parsed, "rule", True, ""

    ref_now = (
        ensure_aware_utc(now).astimezone(CHINA_TZ)
        if now is not None
        else datetime.now(CHINA_TZ)
    )
    llm_data = _parse_with_llm(text, ref_now)
    if llm_data is None:
        return rule_parsed, "rule", True, ""

    merged = dict(rule_parsed)
    llm_note = llm_data.pop("explanation", "")
    for key, value in llm_data.items():
        if key not in merged or merged[key] is None:
            merged[key] = value
    return merged, "llm", False, llm_note


def build_match_draft(
    text: str,
    query: MatchQuery,
    *,
    now: datetime | None = None,
) -> MatchDraft:
    """Build a starter activity draft when the student wants to post a game directly."""
    ref_utc = ensure_aware_utc(now) if now is not None else config.now_utc()
    if query.available_from is not None:
        start = ensure_aware_utc(query.available_from)
        # Never emit a start_time in the past (e.g. querying "今晚" after 18:00 CST),
        # otherwise POST /activities rejects the draft with HTTP 400.
        if start <= ref_utc:
            start = ref_utc + timedelta(hours=1)
        if query.available_to is not None:
            candidate_end = ensure_aware_utc(query.available_to)
            end = min(candidate_end, start + timedelta(hours=2))
            if end <= start:
                end = start + timedelta(hours=2)
        else:
            end = start + timedelta(hours=2)
    else:
        start = ref_utc + timedelta(hours=24)
        end = start + timedelta(hours=2)

    parts = [
        query.time_hint or "",
        query.campus or "",
        f"{query.sport}局" if query.sport else "运动组局",
    ]
    title = "".join(part for part in parts if part)
    if not title:
        title = text.strip()[:24] or "校园运动组局"

    return MatchDraft(
        title=title,
        sport=query.sport,
        campus=query.campus,
        skill_level=query.skill_level or SkillLevel.any,
        start_time=start,
        end_time=end,
        time_hint=query.time_hint,
    )


_SKILL_LABELS = {
    SkillLevel.beginner: "新手",
    SkillLevel.intermediate: "一般",
    SkillLevel.advanced: "熟练",
    SkillLevel.any: "不限水平",
}


def build_match_summary(
    query: MatchQuery,
    items: list[MatchItem],
    *,
    parse_source: str,
    llm_fallback: bool,
    llm_note: str = "",
) -> str:
    """Produce a human-readable explanation of parsed filters and ranking result."""
    bits: list[str] = []
    if query.sport:
        bits.append(f"项目「{query.sport}」")
    if query.campus:
        bits.append(f"校区「{query.campus}」")
    if query.skill_level and query.skill_level is not SkillLevel.any:
        bits.append(f"水平「{_SKILL_LABELS.get(query.skill_level, query.skill_level.value)}」")
    if query.time_hint:
        bits.append(f"时间「{query.time_hint}」")

    parsed_desc = "、".join(bits) if bits else "通用条件"
    source_desc = "大模型增强解析" if parse_source == "llm" and not llm_fallback else "规则引擎解析"
    if items:
        top_reason = items[0].reason.explanation
        msg = (
            f"已识别：{parsed_desc}（{source_desc}），"
            f"为你推荐 {len(items)} 场活动，首选理由：{top_reason}。"
        )
    else:
        msg = (
            f"已识别：{parsed_desc}（{source_desc}），"
            "暂无完全匹配的活动，可前往「发起活动」页面创建新局。"
        )
    if llm_note:
        msg = f"{msg} {llm_note}"
    return msg
