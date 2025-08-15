import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def now_utc():
    return datetime.datetime.now(datetime.UTC)


class User(Base):
    __tablename__ = "users"

    strava_id: Mapped[int] = mapped_column(
        BigInteger, unique=True, index=True, nullable=False
    )
    access_token: Mapped[str] = mapped_column(String, nullable=False)
    refresh_token: Mapped[str] = mapped_column(String, nullable=False)
    expires_at: Mapped[int] = mapped_column(Integer, nullable=False)
    firstname: Mapped[str | None]
    lastname: Mapped[str | None]
    profile_picture_url: Mapped[str | None]
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc, onupdate=now_utc
    )

    activities: Mapped[list["Activity"]] = relationship(
        "Activity", back_populates="user", cascade="all, delete-orphan"
    )


class Activity(Base):
    __tablename__ = "activities"

    strava_id: Mapped[int] = mapped_column(
        BigInteger, unique=True, index=True, nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    name: Mapped[str]
    distance: Mapped[float | None]
    moving_time: Mapped[int | None]
    total_elevation_gain: Mapped[float | None]
    activity_type: Mapped[str | None] = mapped_column("type", String)
    start_date: Mapped[datetime.datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
    average_speed: Mapped[float | None]
    stream_status: Mapped[str] = mapped_column(
        String, default="pending", nullable=False
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc, onupdate=now_utc
    )

    user: Mapped["User"] = relationship("User", back_populates="activities")
    streams: Mapped[list["ActivityStream"]] = relationship(
        "ActivityStream",
        back_populates="activity",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class ActivityStream(Base):
    __tablename__ = "activity_streams"

    activity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("activities.id"), nullable=False
    )
    time: Mapped[int | None]
    distance: Mapped[float | None]
    velocity: Mapped[float | None]
    altitude: Mapped[float | None]

    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc, onupdate=now_utc
    )

    activity: Mapped["Activity"] = relationship("Activity", back_populates="streams")
