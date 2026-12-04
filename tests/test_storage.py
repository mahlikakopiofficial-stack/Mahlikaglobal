from app.storage import create_draft, list_drafts, review_draft

def test_draft_review_lifecycle(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, 'database_path', str(tmp_path / 'test.db'))
    draft_id = create_draft('Sample caption')
    assert list_drafts()[0]['status'] == 'pending_review'
    assert review_draft(draft_id, True) is True
    assert list_drafts()[0]['status'] == 'approved'
    assert review_draft(draft_id, False) is False
