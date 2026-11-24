from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Mapping, Optional

from ergomaker.core.posture_state import PostureStatus
from ergomaker.core.recommendations import get_message

Point = Mapping[str, float]
Landmarks = Mapping[str, Point]


@dataclass(frozen=True)
class AnalyzerConfig:
    """Limites configuráveis. Valores ILUSTRATIVOS: calibrar com testes reais."""

    head_tilt_max: float = 15.0
    shoulder_asymmetry_max: float = 8.0
    torso_tilt_max: float = 10.0
    min_visibility: float = 0.5
    min_presence: float = 0.5
    aspect_ratio: float = 640 / 480  # largura / altura do frame

    @property
    def limits(self) -> dict[str, float]:
        return {
            "head_tilt": self.head_tilt_max,
            "shoulder_asymmetry": self.shoulder_asymmetry_max,
            "torso_tilt": self.torso_tilt_max,
        }


@dataclass(frozen=True)
class PostureResult:
    status: PostureStatus
    metrics: dict[str, float] = field(default_factory=dict)
    issues: tuple[str, ...] = ()
    message: str = ""
    alert: bool = False
    warning_seconds: float = 0.0  # tempo de postura inadequada em contagem

    def to_dict(self) -> dict:
        """Formato do contrato com a interface e a persistência."""
        return {
            "status": self.status.value,
            "metrics": dict(self.metrics),
            "issues": list(self.issues),
            "message": self.message,
            "alert": self.alert,
            "warning_seconds": round(self.warning_seconds, 1),
        }


class PostureAnalyzer:
    def __init__(self, config: Optional[AnalyzerConfig] = None) -> None:
        self.config = config or AnalyzerConfig()
        self._baseline: dict[str, float] = {}

#Calibração compensa o ângulo/posição da webcam
    def calibrate(self, landmarks: Optional[Landmarks]) -> bool:
        """Usa a postura atual (boa) do usuário como referência zero."""
        raw = self._raw_metrics(landmarks)
        if not raw:
            return False
        self._baseline = raw
        return True

    def clear_calibration(self) -> None:
        self._baseline = {}

    @property
    def is_calibrated(self) -> bool:
        return bool(self._baseline)

# Análise
    def analyze(self, landmarks: Optional[Landmarks]) -> PostureResult:
        raw = self._raw_metrics(landmarks)
        if not raw:
            return PostureResult(
                status=PostureStatus.UNKNOWN,
                message=get_message(PostureStatus.UNKNOWN),
            )

        metrics = {
            name: abs(value - self._baseline.get(name, 0.0))
            for name, value in raw.items()
        }

        limits = self.config.limits
        exceeded = {
            name: value / limits[name]
            for name, value in metrics.items()
            if value > limits[name]
        }
# mais grave primeiro maior excesso proporcional ao limite
        issues = tuple(sorted(exceeded, key=exceeded.get, reverse=True))

        status = PostureStatus.WARNING if issues else PostureStatus.GOOD
        return PostureResult(
            status=status,
            metrics={k: round(v, 1) for k, v in metrics.items()},
            issues=issues,
            message=get_message(status, issues),
        )

# Geometria
    def _reliable(self, point: Optional[Point]) -> bool:
        if not point:
            return False
        
# MediaPipe Tasks pode devolver None nesses campos
        visibility = point.get("visibility")
        presence = point.get("presence")
        if visibility is None:
            visibility = 0.0
        if presence is None:
            presence = 1.0  
        return (
            visibility >= self.config.min_visibility
            and presence >= self.config.min_presence
        )

    def _raw_metrics(self, landmarks: Optional[Landmarks]) -> dict[str, float]:
        """Indicadores com sinal, sem baseline. Só inclui os confiáveis."""
        if not landmarks:
            return {}

        get = landmarks.get
        aspect = self.config.aspect_ratio
        raw: dict[str, float] = {}

        l_ear, r_ear = get("left_ear"), get("right_ear")
        if self._reliable(l_ear) and self._reliable(r_ear):
            raw["head_tilt"] = _angle_from_horizontal(l_ear, r_ear, aspect)

        l_sh, r_sh = get("left_shoulder"), get("right_shoulder")
        shoulders_ok = self._reliable(l_sh) and self._reliable(r_sh)
        if shoulders_ok:
            raw["shoulder_asymmetry"] = _angle_from_horizontal(l_sh, r_sh, aspect)

        l_hip, r_hip = get("left_hip"), get("right_hip")
        if shoulders_ok and self._reliable(l_hip) and self._reliable(r_hip):
            shoulder_mid = _midpoint(l_sh, r_sh)
            hip_mid = _midpoint(l_hip, r_hip)
            raw["torso_tilt"] = _angle_from_vertical(hip_mid, shoulder_mid, aspect)

        return raw


def _midpoint(a: Point, b: Point) -> tuple[float, float]:
    return ((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2)


def _angle_from_horizontal(a: Point, b: Point, aspect: float) -> float:
    """Ângulo (-90, 90] da reta a->b em relação à horizontal, em graus."""
    dx = (b["x"] - a["x"]) * aspect
    dy = b["y"] - a["y"]
    angle = math.degrees(math.atan2(dy, dx))
    if angle > 90:
        angle -= 180
    elif angle <= -90:
        angle += 180
    return angle


def _angle_from_vertical(
    bottom: tuple[float, float], top: tuple[float, float], aspect: float
) -> float:
    """Ângulo da reta bottom->top em relação à vertical (0 = ereto)."""
    dx = (top[0] - bottom[0]) * aspect
    dy = top[1] - bottom[1]
    return math.degrees(math.atan2(dx, -dy))