import enum
from dataclasses import dataclass

from ergomaker.integration.pipeline import MonitoringPipeline
from ergomaker.persistence.database import create_session_factory
from ergomaker.persistence.repository import Repository


class Status(enum.Enum):
    GOOD = "GOOD"
    WARNING = "WARNING"


@dataclass(frozen=True)
class FakeResult:
    status: Status
    issues: tuple = ()
    alert: bool = False
    warning_seconds: float = 0.0

    def to_dict(self):
        return {"status": self.status.value, "metrics": {}, "issues": list(self.issues),
                "message": "", "alert": self.alert, "warning_seconds": self.warning_seconds}


class FakeCamera:
    def read(self): return "frame"
    def release(self): pass


class FakeDetector:
    def detect(self, frame, timestamp_ms): return {"nose": {}}
    def draw_landmarks(self, frame): return frame
    def close(self): pass


class FakeAnalyzer:
    def __init__(self, statuses): self._statuses = iter(statuses)
    def analyze(self, landmarks):
        s = next(self._statuses)
        return FakeResult(s, ("head_tilt",) if s is Status.WARNING else ())


class FakeTimer:  # alerta no 3º WARNING seguido
    def __init__(self): self.n = 0
    def update(self, is_bad, now):
        self.n = self.n + 1 if is_bad else 0
        return self.n == 3
    def bad_duration(self, now): return float(self.n)
    def reset(self): self.n = 0


class FakeStats:
    def __init__(self): self.alert_count = 0; self.seconds = {}
    def add(self, status, dt):
        self.seconds[status.value] = self.seconds.get(status.value, 0) + dt
    def to_dict(self):
        return {"good_seconds": self.seconds.get("GOOD", 0),
                "warning_seconds": self.seconds.get("WARNING", 0),
                "unknown_seconds": 0, "alert_count": self.alert_count}


class FakeNotifier:
    def __init__(self): self.alerts = 0; self.closed = False
    def alert(self): self.alerts += 1
    def close(self): self.closed = True


def test_pipeline_grava_mudancas_alertas_e_resumo(tmp_path):
    repo = Repository(create_session_factory(tmp_path / "t.db"))
    ticks = iter(range(100))
    statuses = [Status.GOOD, Status.WARNING, Status.WARNING,
                Status.WARNING, Status.WARNING, Status.GOOD]

    notifier = FakeNotifier()
    p = MonitoringPipeline(FakeCamera(), FakeDetector(), FakeAnalyzer(statuses),
                           FakeTimer(), FakeStats(), repo, clock=lambda: float(next(ticks)),
                           notifier=notifier)
    p.start()
    for _ in statuses:
        p.step()
    p.stop()
    p.close()
    assert notifier.alerts == 1 and notifier.closed

    sessions = repo.list_sessions()
    assert sessions[0]["alert_count"] == 1
    assert sessions[0]["good_seconds"] == 2
    assert sessions[0]["warning_seconds"] == 4

    events = repo.get_events(p.session_id)
    assert len(events) == 4                 # GOOD, WARNING, alerta, GOOD
    assert events[2]["alert"] is True