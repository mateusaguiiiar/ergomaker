from ergomaker.core.posture_state import PersistenceTimer, PostureStatus, SessionStats
from ergomaker.core.recommendations import (
    MESSAGE_GOOD, MESSAGE_UNKNOWN, get_message, get_recommendation,
)


def test_mensagens():
    assert get_message(PostureStatus.GOOD) == MESSAGE_GOOD
    assert get_message(PostureStatus.UNKNOWN) == MESSAGE_UNKNOWN
    assert get_message(PostureStatus.WARNING, ["head_tilt"]) == get_recommendation("head_tilt")
    assert get_recommendation("nao_existe") == "Ajuste sua postura."


def test_timer_alerta_depois_da_persistencia():
    t = PersistenceTimer(persistence_s=5, tolerance_s=1, repeat_interval_s=30)
    assert not t.update(True, 0)
    assert not t.update(True, 4)
    assert t.update(True, 5)          # 5 s seguidos -> alerta
    assert not t.update(True, 10)     # não repete antes de 30 s
    assert t.update(True, 35)         # repete
    assert t.bad_duration(35) == 35


def test_timer_tolera_leitura_boa_curta():
    t = PersistenceTimer(persistence_s=5, tolerance_s=1)
    t.update(True, 0)
    t.update(False, 2)                # 0,5 s bom não zera
    t.update(True, 2.5)
    assert t.bad_duration(3) == 3
    t.update(False, 4)
    t.update(False, 5)                # 1 s bom zera
    assert t.bad_duration(5) == 0


def test_stats():
    s = SessionStats()
    s.add(PostureStatus.GOOD, 10)
    s.add(PostureStatus.WARNING, 4)
    s.add(PostureStatus.UNKNOWN, 1)
    d = s.to_dict()
    assert d["total_seconds"] == 15
    assert d["good_seconds"] == 10 and d["warning_seconds"] == 4
