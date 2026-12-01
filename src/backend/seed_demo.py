"""Seed a small demo dataset so the defence demo is not empty.

Idempotent: running it more than once does not duplicate accounts or
activities. Run it once before starting the server:

    python seed_demo.py

Demo accounts (password for all three is ``demo123456``):

    demo_org   张三  旗山校区  发起三个演示活动
    demo_lisi  李四  旗山校区  已报名「今晚篮球半场 3v3」
    demo_wangwu 王五 铜盘校区  已报名「周末羽毛球双打」
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlalchemy import select

import config
import db
import security
import services
from db import utcnow
from models import (
    Activity,
    ActivityStatus,
    CreditLog,
    Registration,
    RegistrationStatus,
    SkillLevel,
    User,
)
from schemas import ActivityCreate, ReviewCreate

DEMO_PASSWORD = "demo123456"

DEMO_USERS = [
    {
        "username": "demo_org",
        "nickname": "张三",
        "campus": "旗山校区",
        "favorite_sports": "篮球,跑步",
    },
    {
        "username": "demo_lisi",
        "nickname": "李四",
        "campus": "旗山校区",
        "favorite_sports": "篮球,羽毛球",
    },
    {
        "username": "demo_wangwu",
        "nickname": "王五",
        "campus": "铜盘校区",
        "favorite_sports": "羽毛球,乒乓球",
    },
]

DEMO_ACTIVITIES = [
    {
        "title": "今晚篮球半场 3v3",
        "sport": "篮球",
        "campus": "旗山校区",
        "location": "风雨操场",
        "hours": 20,
        "capacity": 6,
    },
    {
        "title": "周末羽毛球双打",
        "sport": "羽毛球",
        "campus": "铜盘校区",
        "location": "羽毛球馆",
        "hours": 48,
        "capacity": 4,
    },
    {
        "title": "明早晨跑 5 公里",
        "sport": "跑步",
        "campus": "旗山校区",
        "location": "田径场",
        "hours": 12,
        "capacity": 8,
    },
]

HISTORICAL_ACTIVITY_TITLE = "上周羽毛球热身局"


def _future(hours: float) -> datetime:
    return datetime.now(UTC) + timedelta(hours=hours)


def _ensure_user(
    session,
    username: str,
    nickname: str,
    campus: str,
    favorite_sports: str,
) -> User:
    user = session.scalars(select(User).where(User.username == username)).first()
    if user is None:
        user = User(
            username=username,
            password_hash=security.hash_password(DEMO_PASSWORD),
            nickname=nickname,
            campus=campus,
            favorite_sports=favorite_sports,
        )
        session.add(user)
        session.flush()
    elif not user.favorite_sports and favorite_sports:
        user.favorite_sports = favorite_sports

    has_initial = session.scalars(
        select(CreditLog).where(
            CreditLog.user_id == user.id,
            CreditLog.event_type == "initial",
        )
    ).first()
    if has_initial is None:
        session.add(
            CreditLog(
                user_id=user.id,
                activity_id=None,
                event_type="initial",
                delta=0,
                score_after=config.RELIABILITY_INITIAL,
                reason="新用户初始信用分",
            )
        )
    session.commit()
    session.refresh(user)
    return user


def _ensure_historical_activity(session, organizer: User, participant: User) -> None:
    existing = session.scalars(
        select(Activity).where(Activity.title == HISTORICAL_ACTIVITY_TITLE)
    ).first()
    if existing is not None:
        return

    past_start = utcnow() - timedelta(days=2)
    activity = Activity(
        organizer_id=organizer.id,
        title=HISTORICAL_ACTIVITY_TITLE,
        sport="羽毛球",
        description="开学热身双打，大家都很准时",
        campus="旗山校区",
        location="羽毛球馆 2 号场",
        latitude=26.0568,
        longitude=119.1972,
        start_time=past_start,
        end_time=past_start + timedelta(hours=2),
        skill_level=SkillLevel.any,
        capacity=4,
        status=ActivityStatus.open,
        checkin_code="8888",
    )
    session.add(activity)
    session.flush()

    session.add(
        Registration(
            activity_id=activity.id,
            user_id=participant.id,
            status=RegistrationStatus.registered,
            note="提前 10 分钟到场",
        )
    )
    session.commit()
    session.refresh(activity)

    services.check_in(session, activity, participant, code="8888")
    services.record_attendance(session, activity, organizer, [participant.id])
    services.create_review(
        session,
        activity,
        organizer,
        ReviewCreate(
            reviewee_id=participant.id,
            score=5,
            tags=["准时", "配合好"],
            comment="准时到场，打球氛围很好",
        ),
    )


def main() -> int:
    db.init_db()  # create tables and the sport catalogue (idempotent)

    with db.SessionLocal() as session:
        users = {
            spec["username"]: _ensure_user(
                session,
                spec["username"],
                spec["nickname"],
                spec["campus"],
                spec["favorite_sports"],
            )
            for spec in DEMO_USERS
        }

        _ensure_historical_activity(session, users["demo_org"], users["demo_lisi"])

        activities: dict[str, Activity] = {}
        for spec in DEMO_ACTIVITIES:
            existing = session.scalars(
                select(Activity).where(Activity.title == spec["title"])
            ).first()
            if existing is not None:
                activities[spec["title"]] = existing
                continue
            payload = ActivityCreate(
                title=spec["title"],
                sport=spec["sport"],
                campus=spec["campus"],
                location=spec["location"],
                start_time=_future(spec["hours"]),
                end_time=_future(spec["hours"] + 2),
                capacity=spec["capacity"],
            )
            activities[spec["title"]] = services.create_activity(
                session, users["demo_org"], payload
            )

        # A couple of sign-ups so the participant list is populated.
        joins = [
            ("今晚篮球半场 3v3", "demo_lisi"),
            ("周末羽毛球双打", "demo_wangwu"),
        ]
        for title, username in joins:
            activity = activities[title]
            already = session.scalars(
                select(Registration).where(
                    Registration.activity_id == activity.id,
                    Registration.user_id == users[username].id,
                )
            ).first()
            if already is None:
                services.join_activity(session, activity, users[username])

    print("演示数据就绪。登录账号（密码均为 demo123456）：")
    for spec in DEMO_USERS:
        print(f"  {spec['username']:<14} {spec['nickname']}（{spec['campus']}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
