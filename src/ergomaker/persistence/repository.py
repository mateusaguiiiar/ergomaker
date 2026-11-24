from datetime import datetime

from sqlalchemy import select

from .models import EventRecord, SessionRecord

STAT_KEYS = ("good_seconds", "warning_seconds", "unknown_seconds", "alert_count")


class Repository:
    """Cada método abre a própria sessão, então pode ser usado de qualquer thread."""

    def __init__(self, session_factory):
        self._factory = session_factory

    def start_session(self) -> int:
        with self._factory() as db:
            record = SessionRecord(started_at=datetime.now())
            db.add(record)
            db.commit()
            return record.id

    def end_session(self, session_id: int, stats: dict) -> None:
        """`stats` é o SessionStats.to_dict() do Lukas."""
        with self._factory() as db:
            record = db.get(SessionRecord, session_id)
            record.ended_at = datetime.now()
            for key in STAT_KEYS:
                setattr(record, key, stats.get(key, 0))
            db.commit()

    def save_event(self, session_id: int, result: dict, timestamp: datetime | None = None) -> None:
        """`result` é o PostureResult.to_dict() do Lukas."""
        with self._factory() as db:
            db.add(EventRecord(
                session_id=session_id,
                timestamp=timestamp or datetime.now(),
                status=result["status"],
                issues=result.get("issues", []),
                metrics=result.get("metrics", {}),
                message=result.get("message", ""),
                alert=result.get("alert", False),
                warning_seconds=result.get("warning_seconds", 0.0),
            ))
            db.commit()

    def list_sessions(self) -> list[dict]:
        """Para a tela de histórico do César, mais recentes primeiro."""
        with self._factory() as db:
            rows = db.scalars(select(SessionRecord).order_by(SessionRecord.started_at.desc()))
            return [
                {
                    "id": r.id,
                    "started_at": r.started_at,
                    "ended_at": r.ended_at,
                    **{k: getattr(r, k) for k in STAT_KEYS},
                    "total_seconds": round(r.good_seconds + r.warning_seconds + r.unknown_seconds, 1),
                }
                for r in rows
            ]

    def get_events(self, session_id: int) -> list[dict]:
        with self._factory() as db:
            rows = db.scalars(
                select(EventRecord)
                .where(EventRecord.session_id == session_id)
                .order_by(EventRecord.timestamp)
            )
            return [
                {
                    "timestamp": e.timestamp,
                    "status": e.status,
                    "issues": e.issues,
                    "metrics": e.metrics,
                    "message": e.message,
                    "alert": e.alert,
                    "warning_seconds": e.warning_seconds,
                }
                for e in rows
            ]