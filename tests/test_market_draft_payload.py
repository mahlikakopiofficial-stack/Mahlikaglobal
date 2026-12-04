from app.storage import create_draft, get_draft

def test_market_snapshot_is_persisted_with_draft(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "database_path", str(tmp_path / "payload.db"))
    snapshot = {"crypto": [{"asset": "bitcoin", "usd": 12345.0}], "updated_at": "2026-12-04T12:00:00+00:00"}
    draft_id = create_draft("MAHLIKA market text", payload=snapshot)
    draft = get_draft(draft_id)
    assert draft["payload"] == snapshot
    assert draft["caption"] == "MAHLIKA market text"
