from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class SessionRecord(Base):
    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    started_at: Mapped[datetime]
    ended_at: Mapped[datetime | None]
    good_seconds: Mapped[float] = mapped_column(default=0.0)
    warning_seconds: Mapped[float] = mapped_column(default=0.0)
    unknown_seconds: Mapped[float] = mapped_column(default=0.0)
    alert_count: Mapped[int] = mapped_column(default=0)

    events: Mapped[list[EventRecord]] = relationship(
        back_populates="session", cascade="all, delete-orphan"
    )


class EventRecord(Base):
    __tablename__ = "posture_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[int] = mapped_column(ForeignKey("sessions.id"), index=True)
    timestamp: Mapped[datetime]
    status: Mapped[str]
    issues: Mapped[list] = mapped_column(JSON, default=list)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    message: Mapped[str] = mapped_column(default="")
    alert: Mapped[bool] = mapped_column(default=False)
    warning_seconds: Mapped[float] = mapped_column(default=0.0)

    session: Mapped[SessionRecord] = relationship(back_populates="events")