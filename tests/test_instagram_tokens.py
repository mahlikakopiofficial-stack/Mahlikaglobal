import json
from datetime import datetime, timedelta, timezone
from app.instagram_tokens import (
    get_instagram_access_token, instagram_token_status, refresh_instagram_access_token
)

def test_token_is_cached_locally_without_being_returned_by_status(tmp_path, monkeypatch):
    from app import config
    token_file = tmp_path / "instagram_token.json"
    monkeypatch.setattr(config.settings, "instagram_token_file", str(token_file))
    monkeypatch.setattr(config.settings, "instagram_access_token", "local-test-token")
    assert get_instagram_access_token() == "local-test-token"
    status = instagram_token_status()
    assert status["connected"] is True
    assert "access_token" not in status
    assert json.loads(token_file.read_text())["access_token"] == "local-test-token"

def test_newly_seen_token_waits_until_24_hours_before_refresh(tmp_path, monkeypatch):
    from app import config
    token_file = tmp_path / "instagram_token.json"
    monkeypatch.setattr(config.settings, "instagram_token_file", str(token_file))
    monkeypatch.setattr(config.settings, "instagram_access_token", "local-test-token")
    result = __import__("asyncio").run(refresh_instagram_access_token())
    assert result["refreshed"] is False
    assert "24 hours" in result["reason"]
