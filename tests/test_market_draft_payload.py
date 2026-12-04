from app.storage import create_draft, get_draft

def test_market_snapshot_is_persisted_with_draft(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "database_path", str(tmp_path / "payload.db"))
    snapshot = {"crypto": [{"asset": "bitcoin", "usd": 12345.0}], "updated_at": "2026-12-04T12:00:00+00:00"}
    draft_id = create_draft("MAHLIKA market text", payload=snapshot)
    draft = get_draft(draft_id)
    assert draft["payload"] == snapshot
    assert draft["caption"] == "MAHLIKA market text"

def test_draft_listing_does_not_expose_market_payload(tmp_path, monkeypatch):
    from app import config
    from app.storage import list_drafts
    monkeypatch.setattr(config.settings, "database_path", str(tmp_path / "payload-list.db"))
    snapshot = {"crypto": [{"asset": "bitcoin", "usd": 12345.0}]}
    create_draft("MAHLIKA market text", payload=snapshot)
    listed = list_drafts()[0]
    assert "payload" not in listed
    assert "payload_json" not in listed
