from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class PostureStatus(str, Enum):
    GOOD = "GOOD"        # indicadores dentro dos limites
    WARNING = "WARNING"  # indicadores de postura inadequada
    UNKNOWN = "UNKNOWN"  # não foi possível avaliar


class PersistenceTimer:
    def __init__(
        self,
        persistence_s: float = 5.0,
        tolerance_s: float = 1.0,
        repeat_interval_s: float | None = 30.0,
    ) -> None:
        self.persistence_s = persistence_s
        self.tolerance_s = tolerance_s
        self.repeat_interval_s = repeat_interval_s
        self.reset()

    def reset(self) -> None:
        self._bad_since: float | None = None
        self._ok_since: float | None = None
        self._last_alert: float | None = None

    def update(self, is_bad: bool, now: float) -> bool:
# Registra uma medição. Retorna True se um alerta deve ser emitido.
        if not is_bad:
            if self._bad_since is not None:
                if self._ok_since is None:
                    self._ok_since = now
                if now - self._ok_since >= self.tolerance_s:
                    self.reset()
            return False

        self._ok_since = None
        if self._bad_since is None:
            self._bad_since = now
            self._last_alert = None

        if now - self._bad_since < self.persistence_s:
            return False

        if self._last_alert is None:
            self._last_alert = now
            return True

        if (
            self.repeat_interval_s is not None
            and now - self._last_alert >= self.repeat_interval_s
        ):
            self._last_alert = now
            return True

        return False

    def bad_duration(self, now: float) -> float:
# Há quantos segundos a postura inadequada está sendo contada.
        return 0.0 if self._bad_since is None else now - self._bad_since


@dataclass
class SessionStats:
#Tempos acumulados da sessão úteis para a tela de resumo.
    good_seconds: float = 0.0
    warning_seconds: float = 0.0
    unknown_seconds: float = 0.0
    alert_count: int = 0

    def add(self, status: PostureStatus, dt: float) -> None:
        if status is PostureStatus.GOOD:
            self.good_seconds += dt
        elif status is PostureStatus.WARNING:
            self.warning_seconds += dt
        else:
            self.unknown_seconds += dt

    @property
    def total_seconds(self) -> float:
        return self.good_seconds + self.warning_seconds + self.unknown_seconds

    def to_dict(self) -> dict:
        return {
            "good_seconds": round(self.good_seconds, 1),
            "warning_seconds": round(self.warning_seconds, 1),
            "unknown_seconds": round(self.unknown_seconds, 1),
            "total_seconds": round(self.total_seconds, 1),
            "alert_count": self.alert_count,
        }