from app.storage import create_draft, review_draft, begin_publication, finish_publication, list_publications

def test_publication_history_tracks_failures(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "database_path", str(tmp_path / "history.db"))
    draft_id = create_draft("Approved post", kind="market")
    assert review_draft(draft_id, True)
    pub_id = begin_publication(draft_id, "youtube")
    finish_publication(pub_id, "failed", error="OAuth token missing")
    rows = list_publications()
    assert rows[0]["platform"] == "youtube"
    assert rows[0]["status"] == "failed"
    assert rows[0]["error"] == "OAuth token missing"
