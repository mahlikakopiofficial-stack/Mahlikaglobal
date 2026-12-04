from app.storage import (
    create_draft, review_draft, begin_publication, finish_publication,
    count_recent_publications, list_drafts
)

def test_publication_requires_approved_draft_and_is_single_submit(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "database_path", str(tmp_path / "pub.db"))
    draft_id = create_draft("Sample post")
    assert begin_publication(draft_id, "instagram") is None
    assert review_draft(draft_id, True) is True
    publication_id = begin_publication(draft_id, "instagram")
    assert publication_id is not None
    assert begin_publication(draft_id, "instagram") is None
    finish_publication(publication_id, "published", remote_id="remote-123")
    assert count_recent_publications("instagram") == 1
    assert list_drafts()[0]["instagram_status"] == "published"
