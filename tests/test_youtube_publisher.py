import asyncio
import pytest
from app.youtube_publisher import publish_one_youtube_draft, publish_approved_youtube_drafts

def test_youtube_publisher_is_off_by_default(monkeypatch):
    from app import config
    monkeypatch.setattr(config.settings, "auto_publish_youtube", False)
    result = asyncio.run(publish_approved_youtube_drafts())
    assert result == {"enabled": False, "published": 0}

def test_youtube_draft_requires_explicit_confirmation():
    with pytest.raises(RuntimeError, match="Confirm"):
        asyncio.run(publish_one_youtube_draft(123, confirm=False))
