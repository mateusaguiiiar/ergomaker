from ergomaker.core.posture_analyzer import PostureAnalyzer
from ergomaker.core.posture_state import PostureStatus


def _pt(x, y):
    return {"x": x, "y": y, "visibility": 1.0, "presence": 1.0}


def pose(ear_y=0.30, sh_y=0.50, sh_half=0.15, hip_y=0.90):
    return {
        "left_ear": _pt(0.45, ear_y), "right_ear": _pt(0.55, ear_y),
        "left_shoulder": _pt(0.5 - sh_half, sh_y), "right_shoulder": _pt(0.5 + sh_half, sh_y),
        "left_hip": _pt(0.40, hip_y), "right_hip": _pt(0.60, hip_y),
    }


def test_sem_landmarks_e_unknown():
    assert PostureAnalyzer().analyze(None).status is PostureStatus.UNKNOWN


def test_postura_reta_e_boa():
    r = PostureAnalyzer().analyze(pose())
    assert r.status is PostureStatus.GOOD
    assert r.issues == ()


def test_cabeca_inclinada_gera_warning():
    p = pose()
    p["right_ear"] = _pt(0.55, 0.36)          # orelha direita bem mais baixa
    r = PostureAnalyzer().analyze(p)
    assert r.status is PostureStatus.WARNING
    assert "head_tilt" in r.issues


def test_calibracao_detecta_proximidade_e_ombros_subindo():
    a = PostureAnalyzer()
    assert not a.calibrate(None)
    assert a.calibrate(pose())
    assert a.analyze(pose()).status is PostureStatus.GOOD

    perto = a.analyze(pose(sh_half=0.18))     # ombros 20% mais largos -> mais perto
    assert "screen_proximity" in perto.issues

    tenso = a.analyze(pose(sh_y=0.44))        # ombros perto das orelhas
    assert "shoulder_elevation" in tenso.issues
