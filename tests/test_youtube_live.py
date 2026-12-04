from app.youtube_live import prepare_live_session, live_session_status

def test_public_live_session_is_disabled_before_network_call():
    try:
        prepare_live_session("MAHLIKA Market Desk", privacy_status="public")
        assert False, "Public live creation should be blocked in initial setup"
    except RuntimeError as exc:
        assert "Public broadcasts are not enabled" in str(exc)

def test_missing_live_state_reports_no_session(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "youtube_live_state_file", str(tmp_path / "live.json"))
    assert live_session_status() == {"configured": False, "status": "no_live_session"}
