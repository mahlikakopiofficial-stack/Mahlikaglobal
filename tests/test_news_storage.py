from app.storage import ingest_news_items, list_major_news, create_news_draft_once, list_drafts

def test_news_deduplication_and_single_draft(tmp_path, monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "database_path", str(tmp_path / "news.db"))
    story = {"title": "Bitcoin ETF sees major market inflows", "source": "Example", "url": "https://example.com/story/1", "published": "2026-12-04T10:00:00+00:00", "summary": "Crypto market flows"}
    inserted = ingest_news_items([story])
    assert len(inserted) == 1
    assert ingest_news_items([story]) == []
    news = list_major_news()
    assert len(news) == 1
    draft_id = create_news_draft_once(news[0]["id"], "MAHLIKA NEWS BRIEF")
    assert draft_id is not None
    assert create_news_draft_once(news[0]["id"], "duplicate") is None
    assert len([d for d in list_drafts() if d["kind"] == "news"]) == 1
