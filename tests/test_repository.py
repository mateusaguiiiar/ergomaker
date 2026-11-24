from ergomaker.persistence.database import create_session_factory
from ergomaker.persistence.repository import Repository


def test_sessao_e_eventos(tmp_path):
    repo = Repository(create_session_factory(tmp_path / "t.db"))
    sid = repo.start_session()
    repo.save_event(sid, {
        "status": "WARNING", "metrics": {"head_tilt": 20.0}, "issues": ["head_tilt"],
        "message": "Alinhe a cabeça", "alert": True, "warning_seconds": 6.0,
    })
    repo.end_session(sid, {
        "good_seconds": 10.0, "warning_seconds": 6.0, "unknown_seconds": 1.0, "alert_count": 1,
    })

    sessions = repo.list_sessions()
    assert len(sessions) == 1
    assert sessions[0]["alert_count"] == 1
    assert sessions[0]["total_seconds"] == 17.0
    assert repo.get_events(sid)[0]["issues"] == ["head_tilt"]