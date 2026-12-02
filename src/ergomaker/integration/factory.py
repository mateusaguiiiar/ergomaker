from pathlib import Path

from ergomaker.integration.arduino import ArduinoAlert
from ergomaker.core.posture_analyzer import PostureAnalyzer
from ergomaker.core.posture_state import PersistenceTimer, SessionStats
from ergomaker.integration.pipeline import MonitoringPipeline
from ergomaker.vision.camera import Camera
from ergomaker.vision.pose_detector import PoseDetector

# src/ergomaker/integration/factory.py -> raiz do repositório
MODEL_PATH = Path(__file__).resolve().parents[3] / "models" / "pose_landmarker_lite.task"


def build_pipeline(repo) -> MonitoringPipeline:
    camera = Camera()
    try:
        detector = PoseDetector(str(MODEL_PATH))
    except Exception:
        camera.release()
        raise
    return MonitoringPipeline(
        camera=camera,
        detector=detector,
        analyzer=PostureAnalyzer(),
        timer=PersistenceTimer(),
        stats=SessionStats(),
        repo=repo,
        notifier=ArduinoAlert(),
    )